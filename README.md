# Tugu Macan Global Video

Pipeline konten video global (audiens luar negeri) untuk Tugu Macan:
fakta unik animasi dua bahasa — proses bertahap yang divisualkan
animasi bergerak, format v3 3D miniatur ±90-100 detik, dirender 2 versi dari visual
yang sama: Inggris untuk Shorts global, Indonesia untuk etalase lokal.

## Standar format TERKUNCI — Taipei 101 v6 (keputusan eko 31 Des 2026 10:50 WIB)
Eko mengunci Taipei 101 v6 (EN/ID ±88 dtk) sebagai standar global:
naskah problem-then-solved, suara Edge TTS neural dengan jeda
koma/titik, visual AI 3D per part dengan kamera mengikuti penjelasan
dan gerakan part detail, style anchor pastel miniatur seragam, dua
versi EN Shorts / ID TikTok-Reels-Facebook dari visual sama, label
ILUSTRASI 3D + label komponen cyan, subtitle kata berjalan.
Produksi harian dirancang **5 segmen kunci** supaya muat kuota
Google Flow gratis. Mengunci standar bukan persetujuan upload —
upload Taipei/video berikutnya tetap menunggu persetujuan terpisah.
Spesifikasi terkunci lengkap: `pipeline/FORMAT-FAKTA-UNIK-ANIMASI.md`
bagian "STANDAR TERKUNCI".

**Format v3 "Fakta Unik Animasi 3D Miniatur"** — arahan eko 30 Des 2026 mengikuti
referensi Animasi Word (format/naskah/durasi disamakan, isi tidak disalin):
hasil akhir sebagai hook → masalah → tahap proses 7-9 dtk per adegan
animasi 3D miniatur (kamera orbit/dolly/tilt, cross-section, pastel
golden hour, subtitle putih-cyan 1-4 kata di 78-82%, label cyan dekat
objek, hard cut) → payoff tersembunyi → penutup bookend hasil akhir +
CTA. Durasi ±90-100 detik samakan referensi.

**Dua versi (keputusan eko 30 Des 2026 19:47 WIB):** satu set visual
animasi, dua render — `-en` narasi+subtitle Inggris untuk YouTube
Shorts global, `-id` narasi+subtitle Indonesia (terjemahan naskah yang
sama) untuk TikTok/Reels/Facebook etalase. Bukan satu video subtitle
campur. Judul/caption/hashtag, QC, dan pengukuran views 24/72 jam
terpisah per bahasa/platform.
Spesifikasi lengkap: `pipeline/FORMAT-FAKTA-UNIK-ANIMASI.md`
Contoh naskah: `pipeline/CONTOH-NASKAH-V2.md`
Generate visual gratis (riset 31 Des 2026): `pipeline/GENERATE-VIDEO-GRATIS.md`
— routing harian Flow dulu (±5 klip/hari), Vids bila kuota live ada,
Dreamina cadangan; style anchor pastel miniatur seragam; verifikasi
kuota live sebelum janji batch, jangan ternak akun/proxy.

Format lama cinematic 30-38 detik (mantis shrimp, immortal jellyfish)
= baseline evaluasi 10 video global pertama, bukan lagi standar produksi.

## Kenapa niche ini
Riset 29 Des 2026: hewan/kucing median 37,4K views/Shorts dan
ASMR/satisfying 45,9K (studi ~40.000 Shorts); edukasi & sains RPM
long-form tertinggi ($10,22/1.000 views, data Studio 300 channel).
Fakta proses (teknik/hewan/alam) = views kelas atas + RPM kelas atas,
tanpa wajah, visual cocok dibuat animasi AI, topik tidak habis.
Cadangan: geografi/peta, horor.

## Alur pipeline (script-flow)
1. Riset topik proses — fakta REAL dari sumber tepercaya, sumber dicatat
2. Naskah Inggris orisinal format v3 — hook hasil akhir, langkah berurutan,
   payoff tersembunyi, penutup bookend (±260-320 kata); terjemahan Indonesia
   natural dari naskah yang sama
3. Voiceover satu suara kontinu per versi (-en Inggris, -id Indonesia),
   -14 LUFS tiap versi
4. Visual animasi 3D miniatur per tahap (generate AI / render lokal
   3D-look), satu gaya konsisten, bukan 2D datar/foto zoom
5. Subtitle putih-cyan 1-4 kata di 78-82% + label cyan dekat objek, per bahasa
6. Render 1080x1920 dua versi `<slug>-en.mp4` + `<slug>-id.mp4` dari
   visual yang sama (Remotion/ffmpeg), preview ringan 720p per versi
7. QC penuh kedua versi terpisah: audio + visual seluruh durasi,
   overlay dalam frame, bahasa subtitle/hook card benar
8. Antre persetujuan eko — TIDAK upload sebelum "siap upload"
9. Upload -en ke Shorts, -id ke TikTok/Reels/Facebook; label AI Yes,
   paid promotion No; ukur views 24/72 jam terpisah per bahasa/platform,
   evaluasi 10 video, satu perbaikan terukur per video

## Status
- Video global ke-1: mantis shrimp cinematic v3 (live Shorts 30 Des 2026)
- Video global ke-2: immortal jellyfish v1 (live Shorts 30 Des 2026)
- Pilot lama tidak diupload: gurita 3 jantung, axolotl (foto zoom, ditolak)
- Taipei 101 v6 dikunci eko 31 Des 2026 10:50 WIB sebagai standar
  global (belum diupload; upload menunggu persetujuan terpisah).
  Spider/tower-crane/septic-tank contoh sebelumnya tidak diupload
  dan bukan standar.
- Bahan referensi: Vidoza (MIT) di-clone lokal sebagai bahan belajar
  pipeline Remotion + Edge TTS; bukan bagian repo ini.

## Aturan
- Fakta wajib terverifikasi, tidak mengarang
- Naskah orisinal sudut pandang sendiri; tidak menyalin transkrip/urutan
  visual/klip kreator lain; variasi antarvideo, jangan template identik
- Lisensi visual dicatat per aset
- Upload selalu menunggu persetujuan eko
