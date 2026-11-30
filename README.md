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

## Mode Clip — Link YouTube → Klip Pendek (dari Claude Code)

Alur tambahan yang terinspirasi dari [AutoClip](https://github.com/zhouxiaoka/autoclip) (MIT): video panjang (podcast, wawancara, talk) dipotong menjadi beberapa klip 9:16 dengan kinetic subtitle bergaya desain repo ini. **Claude Code sendiri yang memilih momen terbaik**, jadi tidak perlu API key LLM; transkripsi berjalan lokal dengan faster-whisper.

**Setup sekali:** `npm install`, `pip install -r requirements.txt`, dan FFmpeg harus ada di PATH.

**Cara pakai:** buka repo ini di Claude Code, lalu tulis misalnya:
> Buat klip dari https://youtu.be/xxxx

Claude Code akan mengikuti skill `youtube-clipper`:

| Tahap | Perintah | Hasil |
|---|---|---|
| C1 Download | `python scripts/ingest_youtube.py <url> --slug <slug>` | `projects/<slug>/source.mp4` |
| C2 Transkripsi | `python scripts/transcribe.py projects/<slug>` | `transcript.json` (timing per kata) + `transcript.md` |
| C3 Pilih momen | Claude menulis `projects/<slug>/clips.md` | **Berhenti untuk review kamu** |
| C4 Potong + 9:16 | `python scripts/cut_clips.py projects/<slug>` | `public/projects/<slug>/clips/clip-NN.mp4` + props JSON |
| C5 Render | `python scripts/render_clips.py projects/<slug>` | `out/<slug>/clip-NN.mp4` |

Format `clips.md` (bisa kamu edit sendiri sebelum tahap C4):
```markdown
## Clip 1 | start: 00:12:03 | end: 00:12:51 | fit: crop | crop_x: 0.5
title: Judul untuk caption upload
hook: Teks layar 3 detik pertama
keywords: kata, kunci
```
- `fit: crop` mengisi layar 9:16 (cocok untuk satu pembicara); `fit: blur` menampilkan frame 16:9 utuh di atas latar blur (cocok untuk dua orang, slide, gameplay).
- `crop_x` menggeser area crop (0 = kiri, 0.5 = tengah, 1 = kanan).
- Waktu boleh perkiraan; pemotong otomatis menempel ke batas kata.

Komposisi Remotion `ClipReel` menambahkan: hook card 3 detik dengan garis sketsa, kinetic subtitle per kata, sorotan + *punch-in zoom* pada kata kunci, dan micro-SFX. File video besar (`source.*`, klip, render) tidak ikut di-commit.

Tips: transkripsi di CPU lambat (model `small` kira-kira 0,3–1x durasi video). Pakai `--model medium` untuk akurasi lebih baik, atau `--device cuda` kalau ada GPU NVIDIA. Kalau YouTube minta login, tambahkan `--cookies-from-browser chrome`. Gunakan hanya video milikmu atau yang boleh dipakai ulang.

## Struktur Utama
- `AGENTS.md` & `.agents/` — aturan dan *skills* (`script-editor`, `motion-editor`) untuk Antigravity.
- `design-system/` — `DESIGN.md` dan `tokens.json` (warna, font, zona aman 9:16, kurva *spring*, preset suara).
- `scripts/` — `parse_script.py`, `generate_audio.py`, `generate_sfx.py`; mode clip: `ingest_youtube.py`, `transcribe.py`, `cut_clips.py`, `render_clips.py`, `clip_tools.py`.
- `CLAUDE.md` & `.claude/skills/youtube-clipper/` — panduan dan skill untuk Claude Code.
- `src/engine/` — `DarkBackdrop`, `CameraRig`, `SceneTransition`, `KineticSubtitle`, `timeline.ts`.
- `src/sketch/` — `SketchCanvas` (`roughjs`) + objek 2D (`sketch-truck`, `sketch-brain`, `sketch-rocket`, `sketch-chart`, `sketch-gear`, `sketch-bulb`).
- `projects/demo-01/` — contoh proyek lengkap dari `raw-idea.md` sampai `timeline.json`.

## Pengujian
```bash
npm test
```
Menjalankan unit test Python (`unittest`), unit test TypeScript (`node --test`), dan `tsc --noEmit`.
