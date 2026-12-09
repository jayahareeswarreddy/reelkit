"""Contact sheet: the cover + each scene's last frame (0.25 s before its end) + 2 s into each scene,
in one image (build/contact.png), so layout problems and seams are reviewed in a single look.
Run on its own:  python -m kit.check <video folder> <video.mp4>
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw

TILE_W = 300


def _frame(video, t, path):
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", str(video),
                    "-map", "0:v:0", "-frames:v", "1", "-vf", f"scale={TILE_W}:-2", str(path)], check=True)
    return Image.open(path).convert("RGB")


def contact_sheet(here, video, names, durs, cover):
    here = pathlib.Path(here)
    tmp = here / "build" / "frames"
    tmp.mkdir(parents=True, exist_ok=True)
    shots = [("cover", 0.1)]
    t = cover
    for n, d in zip(names, durs):
        if d > 3.0:
            shots.append((f"{n} +2s", t + 2.0))
        shots.append((f"{n} end", t + d - 0.25))
        t += d
    tiles = []
    for i, (label, tt) in enumerate(shots):
        im = _frame(video, tt, tmp / f"c{i:02d}.png")
        ImageDraw.Draw(im).text((8, 6), label, fill=(255, 200, 87))
        tiles.append(im)
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    w, h = tiles[0].size
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 6, rows * h + (rows + 1) * 6), (40, 44, 52))
    for i, im in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(im, (6 + c * (w + 6), 6 + r * (h + 6)))
    out = here / "build" / "contact.png"
    sheet.save(out)
    return out


if __name__ == "__main__":
    here = pathlib.Path(sys.argv[1])
    video = here / sys.argv[2]
    T = json.loads((here / "timings.json").read_text())
    names = list(T)
    durs = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                           "csv=p=0", str(here / "build" / f"{n}.mp4")]).decode()) for n in names]
    print(contact_sheet(here, video, names, durs, 0.6))
