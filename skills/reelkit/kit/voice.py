"""Voiceover as ONE continuous take (edge-tts, free), cut into scenes -> audio/*.wav + timings.json

The whole script is spoken in a single call, so the voice flows from line to line with natural pauses
and no silent gaps. Each scene is cut at the midpoint of the pause before its first word.

In the video's voice.py:
    SCRIPT = {"S0_Intro": "Meet the API, the invisible waiter behind every app.", ...}
    from kit.voice import run; run(SCRIPT, __file__)

After recording, kit/pron.py has Whisper listen back and lists mispronounced words (pronunciation.txt).
"""
import asyncio, json, pathlib, re, subprocess
import edge_tts

VOICE = "en-US-AndrewNeural"   # steady tone; the Multilingual voice drifted between sentences
RATE = "+0%"    # normal speed (~180 wpm); +18% was too fast for beginners
END_HOLD = 0.9  # seconds kept after the last word, so the ending can land

# Pronunciation fixes: captions keep the original text, the voice gets these.
SAY = {"RAG": "rag", "Qdrant": "Quadrant"}  # say "rag" as a word, not "R-A-G"
# Code read aloud ("GET slash weather") mumbles: reword it as plain speech instead of adding it here.


def spoken(text, say):
    for k, v in say.items():
        text = re.sub("(?<![A-Za-z])" + re.escape(k) + "(?![A-Za-z])", v, text)
    return text


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


async def synth(text, voice, rate, tries=5):
    # the edge-tts service sometimes drops a request (ConnectionClosedBeforeAudio) and accepts the
    # identical one moments later, so retry with a growing pause instead of failing the build
    for k in range(tries):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
            words, audio = [], bytearray()
            async for ch in comm.stream():
                if ch["type"] == "audio":
                    audio += ch["data"]
                elif ch["type"] == "WordBoundary":
                    words.append({"w": ch["text"], "t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7})
            return bytes(audio), words
        except edge_tts.exceptions.ConnectionClosedBeforeAudio:
            if k == tries - 1:
                raise
            print(f"tts service dropped the request, retrying ({k + 2}/{tries})", flush=True)
            await asyncio.sleep(2 * (k + 1))


def run(script, voice_file, voice=VOICE, rate=RATE, say=None, end_hold=END_HOLD, check=True):
    here = pathlib.Path(voice_file).parent
    say = {**SAY, **(say or {})}
    out = here / "audio"
    out.mkdir(exist_ok=True)
    names = list(script)
    full = " ".join(spoken(script[n], say) for n in names)
    audio, words = asyncio.run(synth(full, voice, rate))
    take = out / "_take.mp3"
    take.write_bytes(audio)
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                           "-of", "csv=p=0", str(take)]).decode().strip())

    # assign the take's word timings to scenes, in order, by each scene's word count
    spans, i = [], 0
    for n in names:
        toks = [norm(t) for t in re.findall(r"[\w'’]+", spoken(script[n], say))]
        seg = words[i:i + len(toks)]
        bad = [(a, b["w"]) for a, b in zip(toks, seg) if a != norm(b["w"])]
        if len(seg) != len(toks) or bad:
            raise SystemExit(f"{n}: word timings don't line up with the script: {bad[:3]} "
                             f"({len(seg)} timings for {len(toks)} words)")
        spans.append(seg)
        i += len(toks)

    # cut points: the middle of the pause before each scene's first word
    cuts = [0.0]
    for prev, nxt in zip(spans, spans[1:]):
        end = prev[-1]["t"] + prev[-1]["d"]
        cuts.append(round((end + nxt[0]["t"]) / 2, 3))
    last_end = spans[-1][-1]["t"] + spans[-1][-1]["d"]
    cuts.append(round(max(total, last_end) + end_hold, 3))

    data = {}
    for k, n in enumerate(names):
        a, b = cuts[k], cuts[k + 1]
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(take), "-ss", f"{a}", "-to", f"{b}",
                        "-af", "apad", "-t", f"{b - a}", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
                        str(out / f"{n}.wav")], check=True)
        ws = [{"w": w["w"], "t": round(w["t"] - a, 4), "d": w["d"]} for w in spans[k]]
        data[n] = {"text": script[n], "audio_dur": round(b - a, 3), "scene_dur": round(b - a, 3), "words": ws}
        print(f"{n}: {b - a:.2f}s, {len(ws)} words")
    (here / "timings.json").write_text(json.dumps(data, indent=1))
    print("total", round(cuts[-1], 2), "s")
    if check:   # Whisper listens back and lists words it heard differently (kit/pron.py)
        from kit import pron
        also = {norm(v): norm(k) for k, v in say.items() if " " not in v}
        pron.check([(out / f"{n}.wav", spoken(script[n], say)) for n in names], also, here / "pronunciation.txt")
