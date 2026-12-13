"""Turn each Hebrew lesson in data/he.json into an m4a with macOS `say`.

Writes audio/he/<NN>-<section_type>.m4a and audio/playlist.json, which lists
the tracks in play order. Run on a Mac:

    python3 generate_audio.py [--voice Carmit] [--rate 175]
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent
TITLES = {"chumash": "חומש", "tanya": "תניא", "tehillim": "תהילים"}


def lesson_text(s: dict) -> str:
    sm = s["summary"]
    title = TITLES.get(s["section_type"], s["section_type"])
    parts = [f"{title}.", sm["summary"]]
    if sm.get("key_takeaway"):
        parts.append("הנקודה המרכזית. " + sm["key_takeaway"])
    if sm.get("practical_lesson"):
        parts.append("לקח מעשי. " + sm["practical_lesson"])
    return "\n\n".join(parts)


def duration(path: Path) -> float:
    out = subprocess.run(["afinfo", str(path)], capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        if "estimated duration" in line:
            return round(float(line.split(":")[1].split()[0]), 1)
    return 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="Carmit")
    ap.add_argument("--rate", type=int, default=175)
    args = ap.parse_args()

    data = json.loads((ROOT / "data/he.json").read_text(encoding="utf-8"))
    out_dir = ROOT / "audio/he"
    out_dir.mkdir(parents=True, exist_ok=True)
    tracks = []
    for i, s in enumerate(data["sections"], 1):
        name = f"{i:02d}-{s['section_type']}.m4a"
        dst = out_dir / name
        with tempfile.TemporaryDirectory() as tmp:
            txt, aiff = Path(tmp, "t.txt"), Path(tmp, "t.aiff")
            txt.write_text(lesson_text(s), encoding="utf-8")
            subprocess.run(["say", "-v", args.voice, "-r", str(args.rate), "-f", str(txt), "-o", str(aiff)], check=True)
            subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", str(aiff), str(dst)], check=True)
        tracks.append({
            "order": i,
            "section_type": s["section_type"],
            "title": TITLES.get(s["section_type"], s["section_type"]),
            "source_ref": s["source_ref"],
            "file": f"audio/he/{name}",
            "duration_sec": duration(dst),
            "content_hash": s["summary"].get("content_hash"),
        })
        print(f"{name}: {tracks[-1]['duration_sec']}s")

    playlist = {"date": data["date"], "hebrew_date": data.get("hebrew_date"), "locale": "he",
                "voice": args.voice, "tracks": tracks}
    (ROOT / "audio/playlist.json").write_text(json.dumps(playlist, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("audio/playlist.json written")


if __name__ == "__main__":
    main()
