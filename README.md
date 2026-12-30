# Tugu Macan Global Video

Pipeline konten video global (audiens luar negeri) untuk Tugu Macan:
fakta unik animasi dua bahasa — proses bertahap yang divisualkan
animasi bergerak, format v2 60-90 detik, dirender 2 versi dari visual
yang sama: Inggris untuk Shorts global, Indonesia untuk etalase lokal.

## Standar format (mulai 31 Des 2026)
**Format v2 "Fakta Unik Animasi"** — arahan eko 30 Des 2026 mengikuti
referensi Animasi Word (format/naskah/durasi disamakan, isi tidak disalin):
hook paradoks 0-3 dtk → masalah → 5-8 langkah proses, tiap langkah satu
visual animasi bergerak → payoff tersembunyi → penutup refleksi + loop +
CTA. Naskah Inggris 150-210 kata, durasi 60-90 detik.

**Dua versi (keputusan eko 30 Des 2026 19:47 WIB):** satu set visual
animasi, dua render — `-en` narasi+subtitle Inggris untuk YouTube
Shorts global, `-id` narasi+subtitle Indonesia (terjemahan naskah yang
sama) untuk TikTok/Reels/Facebook etalase. Bukan satu video subtitle
campur. Judul/caption/hashtag, QC, dan pengukuran views 24/72 jam
terpisah per bahasa/platform.
Spesifikasi lengkap: `pipeline/FORMAT-FAKTA-UNIK-ANIMASI.md`
Contoh naskah: `pipeline/CONTOH-NASKAH-V2.md`

Format lama v3 cinematic 30-38 detik (mantis shrimp, immortal jellyfish)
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
2. Naskah Inggris orisinal format v2 — hook paradoks, langkah berurutan,
   payoff tersembunyi, penutup loop (150-210 kata); terjemahan Indonesia
   natural dari naskah yang sama
3. Voiceover satu suara kontinu per versi (-en Inggris, -id Indonesia),
   -14 LUFS tiap versi
4. Visual animasi proses bergerak per langkah (generate AI / lisensi),
   satu gaya konsisten, bukan foto zoom
5. Subtitle bergerak sinkron kata + hook card 0-3 dtk, per bahasa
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
- Format v2 ditetapkan 30 Des 2026 malam; produksi v2 pertama menunggu
  persetujuan eko.
- Bahan referensi: Vidoza (MIT) di-clone lokal sebagai bahan belajar
  pipeline Remotion + Edge TTS; bukan bagian repo ini.

## Aturan
- Fakta wajib terverifikasi, tidak mengarang
- Naskah orisinal sudut pandang sendiri; tidak menyalin transkrip/urutan
  visual/klip kreator lain; variasi antarvideo, jangan template identik
- Lisensi visual dicatat per aset
- Upload selalu menunggu persetujuan eko
