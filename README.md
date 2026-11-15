# claude-video

Video animasi **Rajah Fasa: Air & CO₂** — 55.8 saat, 9:16 (1080x1920), 30 fps, dengan suara Amir dan Sofia.

Hasil akhir: [`out/rajah-fasa-air-co2.mp4`](out/rajah-fasa-air-co2.mp4)

## Struktur

- `footage/` — bahan asal: `storyboard.json`, `skrip.md` dan `scenes/*.svg|png`.
- `src/animate.js` — enjin animasi. Setiap scene guna SVG asal; elemen digerakkan sebagai fungsi nombor frame (`renderFrame(f)`), ikut masa dalam medan `animasi` storyboard.
- `src/index.html` — pentas 1080x1920 + pratonton masa nyata.
- `scripts/render.cjs` — tangkap 1350 frame dengan Chromium (Playwright), kemudian gabung dengan ffmpeg.
- `audio/suara/NN-watak.mp3` — suara setiap dialog (ElevenLabs v4, bahasa ditetapkan `ms` iaitu Bahasa Melayu Malaysia: Hafiz untuk Amir, Aisyah untuk Sofia).
- `scripts/audio.py` — adun suara, muzik ~105 BPM (ukulele, glockenspiel, synth lembut) dan kesan bunyi; muzik diperlahankan -12 dB semasa watak bercakap. Ia juga menulis `src/timeline.json`.

## Guna

```bash
node scripts/render.cjs
```

```bash
node scripts/render.cjs --serve
```

```bash
node scripts/render.cjs --still 0,200,700
```

Perlu: Node + Playwright (Chromium), ffmpeg, Python 3 + numpy.

## Nota

- Sarikata: Baloo 2 ExtraBold 60 px, putih bergaris luar `#16343A`, dalam jalur y 1150-1300, maksimum 2 baris. Lebar dihadkan 840 px supaya tidak masuk 120 px paling kanan. Dialog panjang dipecah kepada beberapa paparan.
- Dialog terakhir ("Lain bahan, lain rajah fasanya!") tidak diulang sebagai sarikata kerana ia sudah muncul sebagai teks penutup besar, perkataan demi perkataan.
- Suara lebih panjang daripada slot dialog storyboard (45 saat), jadi setiap segmen dialog diregangkan secukupnya (`src/timeline.json`); animasi, sarikata dan mulut watak ikut garis masa yang sama. Suara dipercepat 1.1x sahaja. Buang folder `audio/suara` untuk kembali ke versi 45 saat tanpa suara.
- Nombor dan unit dieja dalam teks suara (cth. "lima perpuluhan satu satu atmosfera"); CO₂ disebut "karbon dioksida"; "condong" dihantar sebagai IPA `/ˈtʃondoŋ/` supaya "c" tidak disebut "k".
- Sorakan "Yeay!" digantikan dengan bunyi loceng penutup.
- Font Baloo 2 dilesenkan di bawah SIL OFL (`src/fonts/OFL.txt`).
