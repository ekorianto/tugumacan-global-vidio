# Excavator hidrolik v4 — laporan render (1 Jan 2027)
Verdict eko: animasi + detail visual v3 kurang. Naskah/suara/label
garis penunjuk dipertahankan, belum upload.
- 8 segmen render ulang Blender 720x1280 30fps: scene_v4_full.py
  (seg1/2/8), scene_v4_cut.py (seg3-7), make_labels_v4.py.
- Detail: track rantai+roda, gigi bucket, kabin kaca+operator, decal,
  baut, selang; tebing strata, debu partikel, truk detail; bayangan
  kontak palsu (shadow Eevee +28dtk/frame ditolak), rim light.
- Animasi: menggali/menuang, ayun beban, getar bodi, kamera dolly/orbit.
- Output ID 78,08dtk -14,00 LUFS, EN 78,00dtk -14,08 LUFS, preview 720p.
- Render satu antrean ±4,4dtk/frame, segmen 938-1466dtk, resume frame
  setelah restart runtime. Dua antrean paralel terbukti lebih lambat.
- Kekurangan: low-poly miniatur, langit pita bergaris, bayangan palsu,
  detail di bawah Satu Menit Jadi Tau. Menunggu verdict eko.
