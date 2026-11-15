# Antigravity Motion Editor

Repositori ini mengubah **Antigravity** menjadi **AI Editor Naskah + AI Video Motion Graphics Editor (9:16)** sesuai gaya desain pribadimu:
- **Dark Aesthetic** dengan grid bergerak dan *spotlight* halus.
- **Kinetic Subtitles** tersinkronisasi per kata dengan sorotan kata inti (`**keyword**`) dan garis bawah sketsa.
- **Objek 2D Semi-Gambaran (`roughjs`)** — ilustrasi vektor bergaya coretan tangan (*line boil* deterministik & *draw-on stroke*), bukan emotikon.
- **Transisi & Kamera Dinamis** — setiap 2–4 detik berganti *beat* dengan `CameraRig` (`zoom-in`, `zoom-out`, `pan-left`, `pan-right`, `drift`) dan `SceneTransition` (`whip-pan`, `zoom-cut`, `slide-morph`, `sketch-wipe`).
- **Voice-Over Gratis (Edge-TTS)** — default suara pria santai Bahasa Indonesia (`id-ID-ArdiNeural`, `rate: "-4%"`, `pitch: "-2Hz"`).

## Alur Kerja 3 Tahap

1. **Tahap 1 — AI Editor Naskah (`script-editor` skill)**
   Minta Antigravity mengolah ide mentah menjadi `projects/<slug>/script.md`. Antigravity wajib menampilkan naskah di chat dan **berhenti** agar kamu bisa mengedit kalimat yang kurang manusiawi sebelum masuk tahap audio.
2. **Tahap 2 — Generate Audio & Word Timings**
   ```bash
   python scripts/generate_audio.py projects/<slug>/script.md
   ```
   Menghasilkan `voiceover.mp3` dan `timeline.json` berisi *timestamp* per kata dan penanda kata inti.
3. **Tahap 3 — Preview & Render Video (Remotion)**
   - Preview interaktif: `npm run studio`
   - Render MP4:
     ```bash
     npx remotion render src/index.ts ReelFromTimeline out/<slug>.mp4 --props=projects/<slug>/timeline.json
     ```

## Struktur Utama
- `AGENTS.md` & `.agents/` — aturan dan *skills* (`script-editor`, `motion-editor`) untuk Antigravity.
- `design-system/` — `DESIGN.md` dan `tokens.json` (warna, font, zona aman 9:16, kurva *spring*, preset suara).
- `scripts/` — `parse_script.py`, `generate_audio.py`, `generate_sfx.py`.
- `src/engine/` — `DarkBackdrop`, `CameraRig`, `SceneTransition`, `KineticSubtitle`, `timeline.ts`.
- `src/sketch/` — `SketchCanvas` (`roughjs`) + objek 2D (`sketch-truck`, `sketch-brain`, `sketch-rocket`, `sketch-chart`, `sketch-gear`, `sketch-bulb`).
- `projects/demo-01/` — contoh proyek lengkap dari `raw-idea.md` sampai `timeline.json`.

## Pengujian
```bash
npm test
```
Menjalankan unit test Python (`unittest`), unit test TypeScript (`node --test`), dan `tsc --noEmit`.
