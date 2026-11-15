#!/usr/bin/env python3
"""Runut bunyi: suara Amir & Sofia + muzik ceria ~105 BPM + kesan bunyi.

Suara (audio/suara/NN-watak.mp3, satu fail bagi setiap dialog dan watak) lebih panjang
daripada slot dialog dalam storyboard, jadi skrip ini mengira garis masa baharu: setiap
segmen dialog diregangkan secukupnya untuk memuatkan suaranya. Garis masa ditulis ke
src/timeline.json dan dibaca oleh enjin animasi supaya gambar, sarikata dan mulut watak
kekal segerak. Muzik diperlahankan -12 dB semasa watak bercakap.

    python3 scripts/audio.py out/audio.wav
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
STORY_DUR = 45.0
FPS = 30
ROOT = Path(__file__).resolve().parent.parent
VOICE_DIR = ROOT / 'audio' / 'suara'
VOICE_TEMPO = 1.1      # suara dipercepat sedikit; selebihnya video yang diregangkan
VOICE_GAP = 0.3        # jeda selepas setiap baris
rng = np.random.default_rng(7)

# Ditetapkan dalam main() selepas garis masa dikira.
DUR = STORY_DUR
N = int(SR * DUR)
BEAT = 60 / 105
BAR = 4 * BEAT
S_PTS = [0.0, STORY_DUR]   # masa storyboard
O_PTS = [0.0, STORY_DUR]   # masa video sebenar


def to_out(t):
    """Masa storyboard (saat) -> masa video sebenar (saat)."""
    return float(np.interp(t, S_PTS, O_PTS))


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(buf, t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf) or i < 0:
        return
    sig = sig[: len(buf) - i]
    buf[i : i + len(sig)] += sig * gain


def tt(d):
    return np.arange(int(d * SR)) / SR


def pluck(m, d=1.1):
    """Petikan tali nilon: harmonik tinggi reput lebih cepat."""
    t, f = tt(d), hz(m)
    s = sum(np.sin(2 * np.pi * k * f * t) * np.exp(-t * (2.5 + 1.6 * k)) / k for k in range(1, 9))
    return s * np.minimum(1, t / 0.003)


def glock(m, d=1.2):
    t, f = tt(d), hz(m)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 4.5)
         + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 9)
         + 0.12 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 16))
    return s * np.minimum(1, t / 0.002)


def pad(notes, d):
    t = tt(d)
    env = np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.4)
    s = sum(np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * 2 * hz(m) * t + 0.6 * np.sin(2 * np.pi * 0.3 * t))
            for m in notes)
    return s * env / len(notes)


def bass(m, d=0.5):
    t, f = tt(d), hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 5) * np.minimum(1, t / 0.005)


def noise(d):
    return rng.standard_normal(int(d * SR))


def lowpass(x, cutoff):
    # Penapis FIR sinc bertetingkap: pantas dan cukup untuk bunyi hingar.
    n = 255
    k = np.sinc(2 * cutoff / SR * (np.arange(n) - (n - 1) / 2)) * np.hanning(n)
    return np.convolve(x, k / k.sum(), mode='same')


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


# ---------- muzik ----------
CHORDS = {  # (suara ukulele, triad pad, bass, nada melodi)
    'C':  ([67, 60, 64, 72], [48, 55, 64], 36, [76, 79, 84]),
    'G':  ([67, 62, 67, 71], [43, 55, 62], 43, [74, 79, 83]),
    'Am': ([69, 60, 64, 69], [45, 52, 60], 45, [72, 76, 81]),
    'F':  ([69, 60, 65, 69], [41, 53, 60], 41, [72, 77, 81]),
    'Dm': ([69, 62, 65, 69], [50, 53, 57], 38, [74, 77, 81]),
    'E':  ([68, 64, 68, 71], [40, 52, 56], 40, [76, 80, 83]),
}
STRUM = [(0, 1, 1.0), (2, 1, 0.8), (3, -1, 0.6), (5, -1, 0.6), (6, 1, 0.85), (7, -1, 0.55)]  # (not 1/8, arah, kuat)
MELODY = [
    [(0, 0), (2, 1), (4, 2), (6, 1)],
    [(0, 2), (3, 1), (4, 0), (6, 1), (7, 2)],
    [(0, 0), (1, 1), (2, 2), (4, 1), (6, 2)],
    [(0, 2), (2, 1), (4, 0), (5, 1), (6, 2)],
]


def progression():
    """Kord setiap bar: C-G-Am-F berulang; minor (sedikit misteri) semasa scene CO2."""
    n = int(round((DUR - 1.6) / BAR)) + 1
    m0, m1 = to_out(26.0), to_out(33.0)
    prog, k, q = [], 0, 0
    for b in range(n):
        t0 = b * BAR
        if b == n - 1:
            prog.append(('C', False))
        elif b == n - 2:
            prog.append(('G', False))
        elif m0 - BAR * 0.4 <= t0 < m1 - BAR * 0.6:
            prog.append((['Am', 'Dm', 'E'][q % 3], True)); q += 1
        else:
            prog.append((['C', 'G', 'Am', 'F'][k % 4], False)); k += 1
    return prog


def music():
    m = np.zeros(N)
    e8 = BEAT / 2
    prog = progression()
    for b, (name, mystery) in enumerate(prog):
        t0 = b * BAR
        uke, triad, root, mel = CHORDS[name]
        last = b == len(prog) - 1
        if last:
            for j, n in enumerate(uke):
                add(m, t0 + j * 0.03, pluck(n, 1.5), 0.3)
            for j, n in enumerate(mel + [mel[0] + 12]):
                add(m, t0 + j * 0.09, glock(n), 0.22)
            add(m, t0, bass(root, 1.2), 0.5)
            continue
        add(m, t0, pad(triad, BAR + 0.3), 0.11 if not mystery else 0.16)
        if b >= 1:
            for step, direction, vel in STRUM:
                order = uke if direction > 0 else uke[::-1]
                for j, n in enumerate(order):
                    add(m, t0 + step * e8 + j * 0.012, pluck(n), 0.14 * vel)
            for beat in (0, 2):
                add(m, t0 + beat * BEAT, bass(root), 0.42)
            add(m, t0 + 3.5 * BEAT, bass(root + 7, 0.3), 0.25)
            for step in range(8):
                sh = highpass(noise(0.05), 5000) * np.exp(-tt(0.05) * 70)
                add(m, t0 + step * e8, sh, 0.035 if step % 2 else 0.05)
        pattern = MELODY[b % len(MELODY)] if not mystery else [(0, 0), (3, 1), (6, 2)]
        for step, idx in pattern:
            add(m, t0 + step * e8, glock(mel[idx]), 0.2)
    return m


def duck_envelope(spans):
    env = np.ones(N)
    low = 10 ** (-12 / 20)
    ramp = int(0.15 * SR)
    for a, b in spans:
        env[max(0, int(a * SR)):min(N, int(b * SR))] = low
    k = np.hanning(2 * ramp)
    return np.convolve(np.pad(env, ramp, mode='edge'), k / k.sum(), mode='same')[ramp:-ramp]


# ---------- suara ----------
def load_voice(path):
    """Nyahkod mp3, buang senyap di hujung, laraskan tempo; pulangkan sampel mono."""
    af = ('silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
          'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
          f'atempo={VOICE_TEMPO}')
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(path), '-af', af,
                          '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, dtype='<f4').astype(np.float64)
    return x * (0.9 / max(1e-6, np.max(np.abs(x))))


def load_voices(dialogs):
    """Senarai (bagi setiap dialog) klip suara; kosong jika fail tiada."""
    out = []
    for i, d in enumerate(dialogs, 1):
        clips = []
        for who in ('amir', 'sofia'):
            f = VOICE_DIR / f'{i:02d}-{who}.mp3'
            if who.capitalize() in d['watak'] and f.exists():
                clips.append(load_voice(f))
        out.append(clips)
    return out


def build_timeline(dialogs, voices):
    """Regangkan setiap segmen dialog supaya suaranya muat."""
    global S_PTS, O_PTS
    starts = [d['mula'] for d in dialogs]
    S_PTS = [0.0] + starts + [STORY_DUR]
    O_PTS = [0.0, starts[0]]
    for i, clips in enumerate(voices):
        seg = S_PTS[i + 2] - S_PTS[i + 1]
        need = max((len(c) / SR for c in clips), default=0) + VOICE_GAP
        O_PTS.append(O_PTS[-1] + max(seg, need))


# ---------- kesan bunyi ----------
def sfx_pop(f0=420, f1=950):
    t = tt(0.09)
    ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / t[-1]) / SR
    return np.sin(ph) * np.exp(-t * 35)


def sfx_ting(m=88):
    return glock(m, 1.0) + 0.4 * glock(m + 12, 1.0)


def sfx_whoosh(d=0.5):
    t = tt(d)
    n = noise(d)
    lo, hi = lowpass(n, 900), lowpass(n, 3500)
    mix = t / d
    return ((1 - mix) * lo + mix * hi) * np.sin(np.pi * t / d) ** 2


def sfx_pencil(d=1.0):
    t = tt(d)
    n = highpass(lowpass(noise(d), 6000), 1800)
    return n * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 6.5 * t))) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)


def sfx_drip():
    t = tt(0.16)
    ph = 2 * np.pi * np.cumsum(1500 * np.exp(-t * 9) + 500) / SR
    a = np.sin(ph) * np.exp(-t * 22)
    out = np.zeros(int(0.4 * SR))
    add(out, 0, a)
    add(out, 0.12, a, 0.45)
    return out


def sfx_clink():
    t = tt(0.5)
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2637, 14), (3520, 18), (4699, 26)))
    out = np.zeros(int(0.8 * SR))
    add(out, 0, s, 0.5)
    add(out, 0.11, s, 0.3)
    return out


def sfx_hiss(d):
    t = tt(d)
    n = highpass(noise(d), 4500)
    return n * (0.7 + 0.3 * np.sin(2 * np.pi * 0.9 * t)) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.6)


def sfx_sparkle():
    out = np.zeros(int(1.6 * SR))
    for j, m in enumerate([84, 88, 91, 96, 100, 103]):
        add(out, j * 0.07, glock(m, 1.0), 0.5)
    return out


def effects():
    s = np.zeros(N)
    fr = lambda f: to_out(f / FPS)
    for f, pitch in ((40, 420), (55, 520), (70, 640)):
        add(s, fr(f), sfx_pop(pitch, pitch * 2.2), 0.5)
    add(s, fr(110), sfx_whoosh(0.6), 0.35)                       # wipe bulat
    add(s, fr(120), sfx_pencil(1.0), 0.10)
    for f, m in ((160, 88), (185, 91), (210, 96)):
        add(s, fr(f), sfx_ting(m), 0.28)
    add(s, fr(289), sfx_whoosh(0.65), 0.35)                      # slide ke atas
    add(s, fr(330), sfx_pencil(1.5), 0.07)
    add(s, fr(400), sfx_ting(88), 0.3)
    add(s, fr(404), sfx_drip(), 0.3)
    add(s, fr(450), sfx_ting(93), 0.3)
    add(s, fr(543), sfx_whoosh(0.45), 0.3)                       # sorotan takat tigaan
    add(s, fr(648), sfx_whoosh(0.4), 0.25)                       # garis lebur jingga
    add(s, fr(686), sfx_clink(), 0.3)
    add(s, fr(769), sfx_whoosh(0.65), 0.35)                      # slide ke kiri
    add(s, fr(780), sfx_pencil(1.0), 0.10)
    add(s, fr(868), sfx_ting(86), 0.3)
    add(s, fr(900), sfx_pencil(1.0), 0.07)
    add(s, fr(1000), sfx_whoosh(fr(1060) - fr(1000)), 0.16)                      # anak panah pemejalwapan
    add(s, fr(1000), sfx_hiss(fr(1190) - fr(1000)), 0.045)                       # desis kabus ais kering
    add(s, fr(1096), sfx_ting(91), 0.3)
    add(s, fr(1180), sfx_whoosh(1.2), 0.4)                       # wipe kabus putih
    add(s, fr(1280), sfx_sparkle(), 0.3)                         # penutup (ganti sorakan)
    return s


def main():
    global DUR, N, BEAT, BAR
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'out/audio.wav')
    story = json.loads((ROOT / 'footage' / 'storyboard.json').read_text())
    dialogs = [d for sc in story['scene'] for d in sc['dialog']]
    voices = load_voices(dialogs)
    build_timeline(dialogs, voices)

    frames = int(round(O_PTS[-1] * FPS))
    DUR = frames / FPS
    O_PTS[-1] = DUR
    N = int(SR * DUR)
    bars = int(round((DUR - 1.6) / (4 * 60 / 105)))        # bilangan bar penuh sebelum kord akhir
    BAR = (DUR - 1.6) / bars
    BEAT = BAR / 4
    (ROOT / 'src' / 'timeline.json').write_text(json.dumps(
        {'fps': FPS, 'total_frames': frames, 'story': S_PTS, 'out': [round(o, 4) for o in O_PTS]}, indent=1) + '\n')

    voice_bus, spans = np.zeros(N), []
    for d, clips in zip(dialogs, voices):
        t0 = to_out(d['mula'])
        for c in clips:
            add(voice_bus, t0, c, 0.85 if len(clips) == 1 else 0.65)
            spans.append((t0, t0 + len(c) / SR))
    if not spans:  # tiada fail suara: kekalkan ruang untuk suara ikut storyboard
        spans = [(d['mula'], d['tamat']) for d in dialogs]

    mus = music()
    mus *= 0.5 / np.max(np.abs(mus))
    mix = mus * duck_envelope(spans) + effects() * 0.8 + voice_bus
    fade = int(0.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    mix *= 10 ** (-1.5 / 20) / np.max(np.abs(mix))
    pcm = (np.stack([mix, mix], axis=1) * 32767).astype('<i2')
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f'Audio: {out} ({DUR:.2f}s, {frames} frame, {60 / BEAT:.1f} BPM, {sum(1 for v in voices if v)} dialog bersuara)')


if __name__ == '__main__':
    main()
