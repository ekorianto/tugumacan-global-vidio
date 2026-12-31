# Pilot Blender DETAIL — segmen peredam Taipei 101 (31 Des 2026)

Belum diupload. Upgrade pilot peredam memakai teknik Layout 3D GSSI:
realisme dari tekstur prosedural/material/pencahayaan, bukan tambah mesh
membabi buta.

## Output
- `pilot-blender-detail-preview.mp4` — 720x1280, 30fps, 5,0 dtk, 150 frame, 4,6 MB
- `scene_peredam_detail.py` — script headless (323 objek)
- `qc-contact.jpg` — frame 10/75/140 diperiksa visual
- `frames/` — 150 PNG render

## Teknik GSSI yang diterapkan
- Bola emas: brick texture prosedural = seam pelat + variasi warna per pelat,
  noise worn roughness, bump seam, baut heksagonal equator.
- Peredam: cat teal worn-paint (noise mengikis cat), ring penguat, seal karet
  hitam, collar baja brushed, piston chrome brushed-steel, label peringatan
  merah-putih, baut kaki heksagonal, selang hidrolik melengkung ke manifold
  ring lantai, strip hazard kuning-hitam.
- Lantai ubin checker + nat brick + kilap poles; kolom seam panel baja;
  mullion jendela + kota mini jendela menyala prosedural di luar.
- Panel kontrol: layar grafik cyan emissive, 3 lampu indikator berkedip
  mengikuti ayunan, tombol warna, gauge tekanan jarum berputar.
- Figur: kaki terpisah + sepatu, rompi stripe reflektif + anyaman kain,
  rambut, mata, pose menunjuk bola / pegang railing / pegang tablet menyala,
  variasi warna kulit dan rompi.
- Pencahayaan: sun golden-hour lebih kontras + fill area + rim point hangat.

## Waktu render terukur (720x1280 Eevee TAA1, CPU software GL)
| Setelan | Per frame | 150 frame (5 dtk) |
|---|---|---|
| Pilot lama (scene sederhana) | 3,14 dtk | 470,7 dtk |
| **Detail, tanpa shadow (dipakai)** | **4,99 dtk** | **749,0 dtk = 12m29d** |
| Detail, shadow nyala (tes 3 frame) | ±17 dtk | ±42 menit (tidak dipakai) |

Estimasi detail tanpa shadow: segmen 10 dtk ±25 menit; video 60 dtk
±2,5 jam; 88 dtk ±3,7 jam render saja. Shadow menaikkan biaya ±3,4x,
tidak masuk akal di mesin ini.

## Penilaian jujur
Vs pilot lama: jauh lebih kaya — pelat emas terbaca, peredam punya identitas
mesin (label/seal/selang/baut), lantai ubin dan hazard memberi skala,
kota terlihat lewat jendela, figur berpose. Biaya naik hanya 1,6x per frame.
Kekurangan tersisa: tanpa shadow kedalaman masih agak flat, panel kontrol
hampir tidak masuk frame kamera orbit ini, rompi figur masih terbaca
bergaris kuat, kota di luar jendela pucat, tekstur emas masih sedikit
berisik di jarak dekat.
Vs AI v6: gaya pastel 100% seragam dan gerakan part presisi tetap
kelebihan Blender; detail interior/kota AI masih lebih kaya dan ada
bayangan/heat shimmer. Blender detail layak jalur cadangan kuota +
topik mekanik presisi, render malam terjadwal.
