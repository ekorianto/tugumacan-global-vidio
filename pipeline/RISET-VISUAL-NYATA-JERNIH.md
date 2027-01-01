# Riset Visual Nyata, Jernih, Rapi — 1 Jan 2027

Permintaan eko 1 Jan 2027 18:02 WIB: cari referensi lain supaya hasil lebih
seperti nyata, jernih, dan rapi. Belum produksi/upload. Laporan ini riset +
rekomendasi pilot, bukan klaim fotoreal.

## Kesimpulan jujur dulu

- Referensi paling nyata (Zack D. Films, Jared Owen, Animagraffs) bukan
  hasil satu tombol: Zack D. memakai artis 3D kontrak per klip (lowongan
  publiknya menyebut modeling, animasi, lighting, rendering, simulasi;
  satu freelancer menyebut Blender sebagai alat utama). Kualitasnya datang
  dari model detail + material + lighting + kamera, bukan resolusi saja.
- Di mesin kita (CPU saja, tanpa GPU), Cycles fotoreal penuh untuk video
  78 detik tidak realistis waktunya (hitungan di bawah). Jalur paling
  menjanjikan: Eevee yang di-upgrade serius (HDRI + tekstur PBR asli +
  bevel + raytracing/Fast GI + TAA naik) untuk gerak, Cycles hanya untuk
  uji still/segmen hero pendek, dan generate AI (Flow/Vids) untuk segmen
  kunci yang butuh kesan premium.
- Jernih/rapi sebagian besar bukan render: label kecil sejajar, subtitle
  2–4 kata, satu label aktif, encode bitrate cukup, dan render mendekati
  resolusi upload (bukan upscale jauh) lebih menentukan ketajaman akhir
  daripada ganti engine.

## Referensi kanal: apa yang membuat terlihat nyata dan rapi

### Zack D. Films (Shorts 3D semi-realistis)
- Semi-realistis, bukan fotoreal: permukaan halus seperti clay/plastik,
  subsurface scattering tipis, specular highlight bersih.
- Lighting dramatis: key light terang, rim light kuat, ambient occlusion,
  background gelap bersih sehingga objek utama paling mengkilap di frame.
  Cahaya berubah mengikuti cerita (terang → gelap/oranye saat bahaya →
  terang lagi).
- Kamera tidak pernah diam: swing, push-in close-up, pull-back tiap 1–2
  detik, drift pelan di antaranya; kamera menembus jendela/pintu alih-alih
  cut ke set baru.
- Cutaway/transparan untuk bagian dalam; caption 2–4 kata putih bold di
  bawah tengah; suara efek di tiap aksi dan ayunan kamera.
- Produksi: artis 3D kontrak per proyek 20–45 detik, Blender disebut
  freelancer-nya. Pelajaran: target kita "semi-realistis bersih" itu
  realistis; "fotoreal seperti foto" bukan standar kanal ini pun.

### Jared Owen / Animagraffs (engineering cutaway)
- Mulai dari objek utuh yang dikenal, lalu panel/lapisan dilepas satu per
  satu sampai mekanisme dalam terlihat; urutan luar → dalam → utuh lagi.
- Label muncul hanya setelah mata penonton sudah di part itu; satu label
  aktif, tidak membanjiri frame callout. Ini kunci "rapi".
- Kamera pull-back saat skala jadi poin, freeze untuk inspeksi, lalu gerak
  lagi mengikuti fase proses.
- Model custom detail + texturing + rigging mekanis adalah penghalang
  utamanya: mahal/lambat dibuat, formatnya sendiri mudah ditiru.

### Animasi Word / Satu Menit Jadi Tau (referensi lokal kita)
- 3D skematik low-poly konsisten satu gaya, caption mengakui ilustrasi 3D +
  narasi AI. Keunggulan mereka kemasan: hook paradoks angka, label kotak
  hitam, nomor langkah, aliran berwarna, figur skala, label ILUSTRASI 3D
  kecil. Sudah kita terapkan v2–v6; sisa gap kita di material/lighting,
  bukan kemasan.

## Teknik Blender gratis di CPU kita

Data terukur kita sendiri (excavator, 720×1280, 30fps, software GL):
Eevee TAA1 tanpa shadow ±4,4 dtk/frame; shadow Eevee penuh tes
80,7–83,5 dtk/frame; TAA4+motion blur 40,3 dtk/frame. Video 78 dtk =
2.340 frame.

### 1. Eevee upgrade (jalur utama yang disarankan)
- Raytracing ON (refleksi + kaca), Fast GI Approximation untuk bounce
  light permukaan kasar, light probe volume di-bake sekali untuk animasi
  panjang. Ini menutup sebagian besar gap Eevee vs Cycles menurut
  panduan Eevee 5.3.
- Samples render 64–128 (dari TAA1 kita sekarang) menghaluskan tepi,
  shadow lembut, dan depth of field; shadow Rays 2–3 bila berbintik.
  Di software GL kita tiap kenaikan harus diukur: TAA16 saja bisa
  belasan dtk/frame. Uji 3 frame dulu sebelum commit satu segmen.
- HDRI Poly Haven (CC0, gratis komersial tanpa atribusi): satu file 2K
  memberi sky lighting + refleksi + background sekaligus. Ini upgrade
  realisme termurah: cahaya lingkungan nyata, bukan lampu datar.
- Tekstur PBR Poly Haven/ambientCG (CC0): diffuse+normal+roughness+
  displacement tanah, metal, karet, beton. Normal map memberi detail
  permukaan tanpa tambah geometri. Data map (roughness/normal) wajib
  Non-Color, diffuse sRGB.
- Bevel semua tepi + subdivision selektif: tepi tajam sempurna adalah
  penanda CGI paling jelas; bevel kecil menangkap highlight seperti
  benda asli. Murah di render, mahal hanya di modeling script.
- Volumetrik ringan (kabut/debu) + bloom di compositor, AO pass
  multiply: kedalaman tanpa shadow penuh.
- Estimasi: bila Eevee upgrade terukur 8–15 dtk/frame di 720×1280,
  video 78 dtk = 5,2–9,8 jam render malam. Masih masuk akal terjadwal;
  shadow penuh 80 dtk/frame = ±52 jam, tidak masuk akal.

### 2. Cycles CPU + OpenImageDenoise (hero saja)
- Cycles path tracing: shadow lembut, refleksi, indirect light benar
  secara fisik; noise di sample rendah dibersihkan OpenImageDenoise
  (CPU, bawaan Blender). Adaptive sampling + noise threshold 0,01–0,03,
  max samples 64 untuk outdoor matahari langsung, pixel filter 1,0 px
  untuk tepi jernih.
- Patokan eksternal: satu tes scene sama 960×540, Cycles CPU 16 sample
  + OIDN ±31,6 dtk/frame vs Eevee ±4,7 dtk/frame di Ryzen 7 (mesin
  lebih kuat dari kita, piksel lebih sedikit dari 720×1280).
- Estimasi kita: 60–120 dtk/frame di 720×1280 → 78 dtk video =
  39–78 jam. Tidak layak full video. Layak: still pembanding dan
  segmen hero 3–5 dtk (180–300 frame ≈ 3–10 jam) atau thumbnail.
- Denoiser animasi bisa flicker antar frame; temporal denoising
  membantu, tetap wajib QC gerak, bukan still saja.

### 3. Generate AI Flow/Vids (segmen kunci premium)
- Sudah terbukti di Taipei v6: kesan premium paling tinggi, gaya pastel
  miniatur, kamera mengikuti part. Batasnya kuota gratis harian
  (rancangan 5 segmen kunci/hari) dan konsistensi gaya antar segmen.
- Paling cocok: hook pembuka + payoff penutup + 1–2 segmen part tersulit
  dimodelkan; Blender mengisi segmen mekanis presisi di tengah dengan
  style anchor yang sama.

### 4. Campuran Blender + AI upscale (hati-hati)
- Upscale per frame (Real-ESRGAN dan sejenisnya) mengarang tekstur beda
  tiap frame → shimmer/flicker; butuh temporal stabilizer dan di CPU
  kita lambat untuk 2.340 frame. Tidak menyelesaikan material/lighting
  yang datar; hanya menajamkan piksel.
- Lebih baik: render lebih dekat ke resolusi upload. 1080×1920 native
  = 2,25× piksel dari 720×1280 → Eevee TAA1 kita ±10 dtk/frame
  (±6,5 jam/78 dtk) sebelum upgrade lain. Kompromi 900×1600
  (1,56× piksel) lalu encode 1080×1920 CRF 16–18 memberi ketajaman
  hampir sama dengan biaya jauh lebih kecil. Sampel tidak menambah
  detail yang tidak muat di resolusi.
- Encode akhir: H.264 CRF 16–18, preset slow, audio 192 kbps; preview
  ringan tetap terpisah untuk verdict eko.

## Perbandingan jalur

| Jalur | Kesan nyata | Waktu 78 dtk (est.) | Biaya | Risiko |
|---|---|---|---|---|
| Eevee sekarang TAA1 | miniatur flat | ±2,9 jam terukur | Rp0 | aliasing, tanpa shadow |
| Eevee upgrade HDRI+PBR+TAA64+raytrace | semi-realistis bersih | 5–10 jam, wajib ukur | Rp0 | software GL lambat tak terduga |
| Cycles CPU OIDN | paling nyata | 39–78 jam | Rp0 | flicker denoise, tidak selesai harian |
| Flow/Vids AI | premium pastel | kuota harian, 5 segmen | Rp0 kuota | gaya antar segmen beda |
| Blender+AI upscale | tajam tapi karangan | render + upscale CPU lama | Rp0 | shimmer tekstur |

## Rekomendasi urutan coba + pilot

1. **Pilot A (paling menjanjikan, 1 segmen 5 dtk): Eevee upgrade.**
   Segmen silinder boom excavator yang sama, render 3 frame uji dulu
   (TAA16/64, raytracing+Fast GI, HDRI Poly Haven 2K, tekstur PBR
   tanah+metal, bevel) ukur dtk/frame, baru render 150 frame penuh
   bila ≤15 dtk/frame. Bandingkan berdampingan dengan v6.
2. **Pilot B (still saja): Cycles OIDN 64 sample** satu frame hero
   segmen sama, ukur waktu dan beda nyatanya. Keputusan Cycles hanya
   dari bukti ini.
3. **Pilot C: campuran** — hook+payoff Flow AI, tengah Blender Eevee
   upgrade, style anchor sama, untuk video global berikutnya.

Pilihan untuk eko: mulai Pilot A saja, Pilot A+B, atau langsung
campuran Pilot C di video berikutnya. Tidak ada yang diupload dari
riset ini.

## Sumber
- https://townrule.com/guides/how-zack-d-films-makes-his-videos/
- https://faceless3d.com/styles/zack-d-films-style
- https://outlierkit.com/channel/jaredowen
- https://www.moonb.io/blog/3d-explainer-videos
- https://shortsfast.com/blog/engineering-youtube-channels-best-examples-by-format/
- https://www.3dcoder.co.in/2026/12/blender-cycles-vs-eevee-render-settings.html
- https://hopabee.com/blender/lighting/eevee-in-depth
- https://blenderlaunchpad.app/blog/how-to-make-blender-render-higher-quality/
- https://www.omnikit3d.com/blog/poly-haven-blender
- Riset lokal: pipeline/RISET-SATU-MENIT-JADI-TAU.md, laporan excavator v6
  (waktu render terukur mesin kita).
