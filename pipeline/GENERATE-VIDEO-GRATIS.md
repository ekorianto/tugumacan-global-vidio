# Generate Video Gratis — Riset & Routing Harian

Riset 31 Desember 2026. Angka kuota/kredit di bawah berasal dari
pengecekan dan laporan pihak ketiga per Desember 2026 — **wajib
verifikasi live per akun sebelum menjanjikan batch produksi**, karena
kuota gratis berubah sewaktu-waktu, beda wilayah, dan beda akun.
Jangan pernah menjanjikan jumlah klip ke eko dari tabel ini saja.

Konteks: kuota Google Vids personal eko habis (0 detik, 31 Des 2026)
setelah dipakai membuat segmen Taipei 101. Pipeline global butuh
jalur generate harian yang gratis, hasil sekelas referensi fakta unik
animasi 3D miniatur, dan bisa dikolaborasikan ke repo ini: prompt,
style anchor, dan routing dicatat di sini supaya produksi harian
konsisten siapa pun/agen mana pun yang menjalankannya.

## Tabel provider

| Provider | Kuota gratis (cek Des 2026, verifikasi live) | Watermark | Lisensi komersial | Catatan |
|---|---|---|---|---|
| **Google Flow** (Veo 3.1 Lite) | ±50 kredit/hari, refill harian ≈ ±5 klip 8 detik 720p | Tidak ada watermark terlihat (SynthID tak terlihat) | Ikuti ketentuan Google; label AI tetap wajib saat upload | **Jalur harian utama yang direkomendasikan.** Eko sudah pernah memakai Flow gratis untuk klip GSSI dan hasilnya dinilai bagus. |
| **Google Vids** (Omni) | Kuota detik per akun; personal eko **0 detik** (31 Des 2026), akun kerja terakhir tercatat 370 detik (29 Des 2026, **belum diverifikasi ulang**) | Tidak ada watermark terlihat pada klip Taipei 101 | Ikuti ketentuan Google; label AI tetap wajib | Kualitas terbukti di Taipei 101 v5/v6. Pakai hanya bila kuota live terbukti ada. |
| **Dreamina** (Seedance) | ±120 kredit/hari untuk akun US; wilayah lain berbeda; saldo eko pernah 0 | Ada watermark | Periksa ketentuan Dreamina sebelum monetisasi | Cadangan saja; watermark menurunkan kesan premium dan saldo pernah habis. |
| **Kling** | Kredit gratis bulanan kecil, jumlah tidak diterbitkan resmi | Ada watermark | Gratis = non-komersial | Tidak cocok untuk etalase yang dimonetisasi. |
| **Hailuo** | Paket selamat datang sekali ±150 kredit, kedaluwarsa ±3 hari | Ada watermark | Periksa ketentuan Hailuo | Sekali pakai, bukan jalur harian. |
| **PixVerse** | ±30 kredit/hari | Periksa live | Periksa live | Cadangan tambahan bila Flow/Vids habis. |
| **Open-source lokal** (Wan2.2, HunyuanVideo 1.5, LTX-2.5, CogVideoX) | Gratis tanpa batas kredit | Tidak ada | Lisensi per model, periksa sebelum komersial | Butuh GPU ±14-24 GB. Mesin Muse saat ini CPU saja, tidak sanggup kualitas referensi. Opsi masa depan bila ada GPU, **bukan jalur sekarang**. |

## Routing harian (urutan pakai)

1. **Google Flow dulu.** ±5 klip/hari = satu video 5 segmen kunci,
   atau hemat: generate hanya segmen kunci yang part-nya harus detail
   (hook cutaway, payoff, close-up part yang dijelaskan), segmen
   penghubung memakai visual yang sudah ada/render lokal pendukung.
   Rancang naskah 5 segmen visual sejak awal supaya pas kuota harian,
   bukan memotong video 9 segmen jadi tanggung.
2. **Google Vids bila kuota live ada.** Cek sisa detik di panel
   pembuatan sebelum mulai; akun kerja 370 detik (29 Des) belum
   diverifikasi ulang, jangan diasumsikan masih ada.
3. **Dreamina/PixVerse sebagai cadangan** hanya bila Flow dan Vids
   habis dan eko menyetujui watermark/ketentuannya untuk video itu.
4. Kling/Hailuo tidak masuk routing rutin (non-komersial/sekali pakai).
5. Open-source lokal hanya bila suatu saat ada GPU 14-24 GB.

Satu video global dua versi (-en Shorts, -id TikTok/Reels/Facebook)
tetap dari **satu set visual yang sama** — kuota generate tidak
digandakan per bahasa.

## Style anchor seragam (terbukti di Taipei 101 v6)

Enam segmen pengganti v6 digenerate dengan jangkar gaya yang sama
persis di awal setiap prompt dan hasilnya satu keluarga visual.
Pakai jangkar ini verbatim di setiap prompt segmen, lalu tambahkan
part + gerakan kamera spesifik kalimat yang dijelaskan:

> clean pastel 3D schematic miniature diorama animation, soft diffuse
> golden-hour light, teal and warm pastel colors, smooth low-poly
> rounded shapes, tiny faceless human figures for scale, slow orbit
> camera, detailed moving parts, no text, no watermark, no subtitles,
> not photorealistic, not dark cinematic

Aturan prompt per segmen (penilaian eko 31 Des 2026: visual harus
detail sesuai yang dijelaskan, kamera pas menyesuaikan penjelasan,
gerakan part yang dijelaskan detail):

- Satu segmen = satu part/langkah yang sedang dinarasikan; kamera
  dikunci ke part itu (zoom masuk, orbit, dolly, tilt), tidak diam.
- Sebutkan gerakan part-nya eksplisit (berayun, memompa, dilas,
  retak bertahap), bukan hanya nama objeknya.
- Subjek konsisten antar segmen: sebutkan warna/bentuk khas subjek
  yang sama di tiap prompt.
- Tanpa teks/subtitle/watermark di hasil generate; subtitle dan
  label komponen ditambahkan saat render, per bahasa.
- Verifikasi frame tiap klip sebelum rakit: part terbaca, gaya
  seragam, tidak ada teks aneh. Segmen yang gayanya melenceng
  digenerate ulang, bukan dipaksakan.

## Blender — jalur resmi pelengkap/cadangan kuota (keputusan eko 31 Des 2026)

Pilot peredam Taipei 101 (31 Des 2026, `pipeline/blender/`) dinilai
eko bagus dan waktu rendernya tidak masalah baginya ("Nggk delay
juga", 11:51 WIB). Blender resmi jadi jalur pelengkap dan cadangan
saat kuota generate AI habis:

- Gratis penuh, tanpa kuota/watermark; animasi dibuat otomatis dari
  script Python headless, satu script per part yang dinarasikan,
  kamera dikunci ke part itu, gaya pastel miniatur standar v6.
- Render CPU terukur: 5 detik 720x1280 = 7m54d; estimasi 60 detik
  ±94 menit, 88 detik ±2,3 jam. Render dijadwalkan malam hari
  supaya tidak mengganggu produksi pagi; durasi render bukan
  penghalang menurut eko.
- Paling cocok part mekanis presisi (peredam, crane, katup, roda
  gigi); interior/detail organik tetap lebih kuat generate AI.
  Routing: Flow/Vids untuk segmen kunci, Blender mengisi segmen
  mekanis dan menggantikan segmen saat kuota habis.

## Aturan keras

- **Jangan ternak akun / proxy / VPN untuk mengakali kuota.**
  Satu akun per layanan, kuota apa adanya. Menambah akun gratis
  untuk memperbanyak kredit melanggar ketentuan layanan dan
  berisiko akun utama ikut kena.
- **Verifikasi kuota live sebelum janji batch.** Tabel ini riset
  pihak ketiga Desember 2026, bukan janji provider.
- Jalur berbayar apa pun (kredit/top-up/langganan) hanya dengan
  persetujuan eko per penggunaan, biaya ditunjukkan dulu.
- Label AI = Ya saat upload untuk semua visual generate, paid
  promotion = No untuk global/etalase (campaign mengikuti brief).
- File hasil generate diunduh otomatis ke workspace Muse dan
  dicatat di `sources.md` folder video (provider, tanggal, prompt),
  supaya lisensi visual per aset terlacak.
- Upload tetap menunggu persetujuan eko ("siap upload").
