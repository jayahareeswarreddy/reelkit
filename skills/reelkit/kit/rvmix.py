"""Audio for Remotion reels: the voice clips after the cover + kit music (ducked under the voice) + kit sound effects
-> two-pass loudnorm to -14 LUFS -> build/audio.m4a.

In a reel's cues.py:
    from kit.rvmix import Timings, mix
    T = Timings(__file__); w = T.w; F = 1 / 30
    CUES = {"S0_Intro": [("whoosh", 0.0, 0.7), ("pop", w("S0_Intro", "agents"), 0.8, 1.1)], ...}
    if __name__ == "__main__": mix(__file__, CUES)
A cue is (sound, seconds into the scene, gain[, pitch]). Sounds: pop tick whoosh chime thud flip.
"""
import json, pathlib, subprocess

COVER = 0.6  # seconds; must match COVER (frames / 30) in rv/src/lib.tsx


class Timings:
    def __init__(self, cues_file):
        self.here = pathlib.Path(cues_file).resolve().parent
        self.T = json.loads((self.here / "timings.json").read_text())

    def w(self, scene, word, nth=0):
        """seconds into the scene when the nth `word` is spoken"""
        norm = lambda s: "".join(c for c in s.lower() if c.isalnum() or c == "'")
        hits = [x["t"] for x in self.T[scene]["words"] if norm(x["w"]) == word]
        if len(hits) <= nth:
            raise SystemExit(f'{scene}: no word "{word}" #{nth}. Words: {" ".join(norm(x["w"]) for x in self.T[scene]["words"])}')
        return hits[nth]


def _run(here, cmd):
    subprocess.run(cmd, cwd=here, check=True)


def mix(cues_file, cues):
    from kit import music, sfx   # numpy + scipy, only needed for the mix
    here = pathlib.Path(cues_file).resolve().parent
    T = json.loads((here / "timings.json").read_text())
    names = list(T)
    missing = [n for n in names if n not in cues]
    if missing:
        print("no cues for:", ", ".join(missing))
    durs = [T[n]["audio_dur"] for n in names]
    total = (round((COVER + sum(durs)) * 30) + 24) / 30   # same length as the Remotion composition
    (here / "build" / "cues").mkdir(parents=True, exist_ok=True)
    for n in names:
        cs = [{"s": c[0], "t": max(0.0, c[1]), "g": c[2], "p": c[3] if len(c) > 3 else 1.0} for c in cues.get(n, [])]
        (here / "build" / "cues" / f"{n}.json").write_text(json.dumps({"cues": cs}))
    music.make(here, total)
    print("sound effects:", sfx.render(here, names, durs, COVER), "cues")
    lst = here / "build" / "voice.txt"
    lst.write_text("".join(f"file '{(here / 'audio' / (n + '.wav')).as_posix()}'\n" for n in names))
    _run(here, ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-af",
                f"adelay={int(COVER * 1000)}:all=1,apad=whole_dur={total}", "-ar", "48000", "build/voice.wav"])
    _run(here, ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", "build/voice.wav", "-i", "music.wav", "-i", "build/sfx.wav", "-filter_complex",
                "[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v1][v2];[1:a]aresample=48000,aformat=channel_layouts=stereo[m];"
                "[2:a]aresample=48000,aformat=channel_layouts=stereo[s];[m][v1]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[md];"
                "[v2][md][s]amix=inputs=3:duration=first:normalize=0[a]", "-map", "[a]", "-c:a", "pcm_s16le", "build/mixed.wav"])
    meas = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", "build/mixed.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          cwd=here, capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    # ffmpeg 9.1: the default AAC coder (nmr) hangs; twoloop sometimes asserts, then fast works
    for coder in ("twoloop", "fast"):
        try:
            _run(here, ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", "build/mixed.wav", "-af", ln, "-c:a", "aac", "-aac_coder", coder, "-b:a", "192k", "-ar", "48000", "build/audio.m4a"])
            print(f"build/audio.m4a ({coder}), {total:.2f} s")
            return total
        except subprocess.CalledProcessError:
            print(coder, "AAC encode failed, trying the next coder")
    raise SystemExit("audio encode failed")
