"""Pronunciation check: Whisper listens to the recorded take and lists every script word it heard differently.

edge-tts can mumble code-like lines ("GET slash weather"), swallow endings ("crashed" -> "crash") or say names the
American way. A word that a speech model can't hear back is a word a viewer may not hear either.
Fix a flagged word by respelling it in voice.py's SAY map (captions keep the original) or by rewording the line.

Runs automatically at the end of voice.run() when faster-whisper is installed; prints a report and writes
pronunciation.txt. It never stops the build: some flags are harmless (Whisper writes "26" for "twenty six").
"""
import difflib, re, subprocess

NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
       "8": "eight", "9": "nine", "10": "ten"}
SAME = {"ok": "okay", "okay": "okay", "percent": "%", "%": "%"}
LOW = 0.2   # a word Whisper heard right but with less confidence than this is flagged as unclear


def _norm(w):
    w = re.sub(r"[^a-z0-9'%]", "", w.lower().replace("’", "'"))
    return SAME.get(w, w)


def _load(path):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


_MODELS = {}


def _model(name):
    from faster_whisper import WhisperModel
    if name not in _MODELS:
        _MODELS[name] = WhisperModel(name, device="cpu", compute_type="int8")
    return _MODELS[name]


def heard(path, model="small"):
    """[(word, probability)] that Whisper hears in the audio file."""
    m = _model(model)
    segs, _ = m.transcribe(_load(path), language="en", word_timestamps=True)   # decoded by ffmpeg: PyAV-proof
    return [(w.word.strip(), w.probability) for s in segs for w in s.words]


def compare(script_words, heard_words, also=None):
    """Script words Whisper heard differently, or barely heard. also: {spoken word: original word} (SAY map)."""
    also = also or {}
    a = [_norm(w) for w in script_words]
    hb = [(_norm(w), p) for w, p in heard_words]
    hb = [(NUM.get(w, w), p) for w, p in hb if w]
    b = [w for w, _ in hb]
    flags = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                if hb[j1 + k][1] < LOW and len(b[j1 + k]) > 2:   # "a", "of": low scores are noise
                    flags.append((script_words[i1 + k], b[j1 + k], f"unclear ({hb[j1 + k][1]:.2f})"))
            continue
        said, got = script_words[i1:i2], b[j1:j2]
        if not said:
            continue
        if any(c.isdigit() for c in "".join(got)):          # "twenty six" -> "26": a number, not a mumble
            continue
        if [also.get(_norm(w), _norm(w)) for w in said] == got:
            continue
        if "".join(also.get(_norm(w), _norm(w)) for w in said) == "".join(got):   # localhost = "local host"
            continue
        ctx = " ".join(script_words[max(0, i1 - 3):i2 + 2])
        flags.append((" ".join(said), " ".join(got) or "(nothing)", f"heard differently, in: ...{ctx}..."))
    return flags


def check(clips, also=None, out=None, model="small"):
    """clips: [(audio file, the text spoken in it)], one per scene. Checked scene by scene: on a 40 s take Whisper
    sometimes skips a whole stretch it heard fine, which would be a false alarm."""
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        print("pronunciation check skipped: pip install faster-whisper to turn it on")
        return None
    flags = []
    for path, text in clips:
        name = getattr(path, "stem", str(path))
        flags += [(name, *f) for f in compare(re.findall(r"[\w'’%]+", text), heard(path, model), also)]
    lines = [f'  {n}: "{s}" -> heard "{h}"  [{why}]' for n, s, h, why in flags]
    report = "pronunciation check: " + ("all words heard clearly" if not flags else
                                       f"{len(flags)} word(s) to fix (respell in SAY or reword)\n" + "\n".join(lines))
    print(report)
    if out:
        out.write_text(report + "\n", encoding="utf-8")
    return flags
