"""Build the video.  python3 build.py [--preview] [--only 3,4]"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--preview", action="store_true", help="only render the final state of each slide")
ap.add_argument("--only", default=None, help="comma list of slide indices (preview)")
ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output"))
args = ap.parse_args()

from script import slides  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
os.makedirs(BUILD, exist_ok=True)
out_dir = os.path.abspath(args.out)
os.makedirs(out_dir, exist_ok=True)
r = engine.Renderer(slides)

if args.preview:
    only = set(int(x) for x in args.only.split(",")) if args.only else None
    r.preview(os.path.join(BUILD, "preview"), only)
    print("preview written to", os.path.join(BUILD, "preview"))
    sys.exit(0)

engine.synth_all(slides, os.path.join(BUILD, "tts"))
total, cues, clips = engine.build_timeline(slides)
print(f"total duration {total / 60:.1f} min, {len(cues)} subtitle cues")
name = "Chapter1_Reaction_Kinetics_1.1-1.4"
srt = os.path.join(out_dir, name + ".srt")
engine.write_srt(cues, srt)
wav = os.path.join(BUILD, "voice.wav")
engine.write_audio(total, clips, wav)
with open(os.path.join(out_dir, name + "_chapters.txt"), "w") as f:
    for i, sl in enumerate(slides):
        lab = sl.title or ""
        if sl.kind == "section":
            lab = f"Subtopic {sl.section[0]}: {sl.section[1]}"
        elif sl.kind in ("example", "practice"):
            lab = f"{sl.label} – {sl.title}" if sl.title else sl.label
        elif sl.kind == "title":
            lab = "Introduction: Chapter 1 Reaction Kinetics"
        elif sl.kind == "end":
            lab = "End"
        lab = lab.title() if lab.isupper() else lab
        m, s_ = divmod(int(sl.t0), 60)
        f.write(f"{m:02d}:{s_:02d}  {lab}\n")
silent = os.path.join(BUILD, "video_silent.mp4")
r.render(total, cues, silent)
final = os.path.join(out_dir, name + ".mp4")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", wav, "-i", srt,
                "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-metadata:s:a:0", "language=eng",
                "-metadata", "title=Chapter 1 Reaction Kinetics (1.1-1.4)", "-movflags", "+faststart",
                "-shortest", final], check=True)
print("done:", final)
