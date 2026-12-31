# Pilot Blender — segmen peredam Taipei 101 (31 Des 2026)

Belum diupload. Pilot gratis untuk mengukur apakah Blender bisa jadi jalur
animasi pelengkap standar v6 di mesin CPU saja.

## Output
- `pilot-blender-peredam-preview.mp4` — 720x1280, 30fps, 5,0 dtk, 150 frame, 1,1 MB
- `scene_peredam.py` — script Blender headless (bola emas berayun, 8 peredam
  hidrolik piston memompa mengikuti ayunan, kabel baja, figur skala, kamera
  orbit terkunci ke peredam)
- `qc-contact.jpg` — frame 10/75/140
- `frames/` — 150 PNG hasil render (147 MB, bisa dihapus)

## Instalasi terukur
- Blender **5.3.1** portable resmi (tarball linux x64 388 MB dari mirror
  blender.org; download.blender.org langsung 403 dari mesin ini)
- Unduh 2m09d + ekstrak 35d = **±2m44d**, terpasang di
  `~/workspace/tools/blender/blender-5.3.1-linux-x64/`, tanpa sudo, tanpa
  mengubah sistem di luar workspace.
- Eevee headless butuh libEGL yang tidak ada di mesin: .deb libegl1 +
  libegl-mesa0 diunduh dari arsip Ubuntu, diekstrak ke
  `~/workspace/tools/blender/egl-libs/`, dijalankan via Xvfb +
  `LIBGL_ALWAYS_SOFTWARE=1` (software GL, tanpa GPU).

## Waktu render terukur (720x1280, mesin CPU 4 core, RAM 7,8 GB)
| Engine | Setelan | Per frame | 150 frame (5 dtk) |
|---|---|---|---|
| Eevee | TAA 16 + shadow | ±80 dtk | ±3,3 jam (dihentikan) |
| Eevee | TAA 4, tanpa shadow | ±20 dtk | ±50 menit |
| **Eevee (dipakai)** | **TAA 1, tanpa shadow** | **±3,14 dtk** | **470,7 dtk = 7m51d terukur** |
| Cycles CPU | 8 sampel + denoise | ±38 dtk | ±95 menit |
| Workbench | studio light | ±1,4 dtk | ±3,5 menit |

Render penuh terukur: RENDER_SECONDS=470.7 untuk 150 frame
(7m54d wall termasuk start Blender).

## Estimasi produksi
- 1 segmen 10 dtk (300 frame) Eevee TAA1: ±16 menit.
- Video 60 dtk (1.800 frame): ±94 menit render saja.
- Video 88 dtk (2.640 frame): ±2,3 jam render saja.
- 5 segmen kunci per hari ala Flow: tetap ±94 menit untuk total 60 dtk,
  karena yang dihitung total frame, bukan jumlah segmen.
- Workbench 60 dtk: ±42 menit, tapi visual flat.
- Catatan: angka ini untuk scene sederhana 1 ruangan. Scene kota/menara
  penuh dengan banyak objek akan lebih lambat.

## Penilaian jujur vs segmen peredam AI v6
Kelebihan Blender: geometri presisi dan bersih, gerakan piston persis
mengikuti ayunan bola (tidak mungkin meleset seperti generate AI), gaya
pastel konsisten antar segmen karena material yang sama, tanpa kuota,
tanpa watermark, bisa diulang persis.
Kekurangan: interior jauh lebih sederhana dari segmen AI v6 (dinding polos,
tanpa detail observasi/jendela kota), piston cyan terlihat panjang seperti
kaki, tanpa heat shimmer, tanpa shadow (dimatikan demi kecepatan) sehingga
kedalaman berkurang, figur manusia sangat sederhana. Kesimpulan: layak
sebagai pelengkap part mekanis presisi dan cadangan saat kuota generate
habis, belum menggantikan generate AI untuk keseluruhan video.
