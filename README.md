# Chemistry 2 – Chapter 1 Reaction Kinetics (Subtopics 1.1 – 1.4)

An explainer video (about 33 min, 1080p) with an English voice-over and English subtitles. It follows the
Chapter 1 module (pages 3–16).

| File | What it is |
|---|---|
| `output/Chapter1_Reaction_Kinetics_1.1-1.4.mp4` | The video. Subtitles are burned in, and there is also a selectable English subtitle track |
| `output/Chapter1_Reaction_Kinetics_1.1-1.4.srt` | Subtitles as a separate file (for YouTube, LMS, etc.) |
| `output/Chapter1_Reaction_Kinetics_1.1-1.4_chapters.txt` | Timestamps for each slide (paste into a YouTube description) |

## Contents
* **1.1 Description of Reaction Rate**: definition, unit, rate for a reactant (−d[A]/dt) and a product (+d[B]/dt), Figure 1.1, Examples 1.1–1.2, Practice 1.1
* **1.2 Differential Rate Equation**: definition, general equation with stoichiometric coefficients, Examples 1.3–1.4, Practice 1.2
* **1.3 Rate Law, Order of Reaction, Half-Life**: rate law, order, Examples 1.5–1.6, unit of k, Practice 1.3, integrated rate equations, half-life, Table 1.1, Examples 1.7–1.8, Practice 1.4
* **1.4 Theory of Collisions**: collision theory, effective collisions (animated), activation energy, transition state theory, energy profile diagrams (Figure 1.2, Table 1.2), Example 1.9, Practice 1.5

## Rebuilding
The source is in `video/`. `script.py` holds every slide and the narration, `engine.py` handles rendering, timing and subtitles, and `graphs.py` draws the graphs and animations.

```bash
pip install edge-tts matplotlib numpy pillow   # plus ffmpeg
cd video
python3 build.py --preview    # renders a PNG of each slide into video/build/preview
python3 build.py              # full build: voice-over, render, mux into output/
```
Edit the narration or slides in `script.py` and rebuild. The voice is Microsoft Edge neural TTS (`en-US-AvaNeural`).
Fonts: DejaVu Sans, and Poppins (SIL OFL, `video/fonts/`).
