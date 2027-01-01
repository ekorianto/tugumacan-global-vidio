# Pilot Eevee Upgrade — Segmen Silinder Boom, 1 Jan 2027

Pilihan eko 1 Jan 2027 18:28 WIB (Pilot A dari RISET-VISUAL-NYATA-JERNIH.md).
Belum upload. Segmen silinder boom excavator 5 detik, komposisi sama v6 seg5.

## Hasil
- Preview 720x1280: `pilot-eevee-silinder-boom-preview.mp4` (511 KB)
- Master 1080x1920 CRF17: `pilot-eevee-silinder-boom-master.mp4` (2,2 MB, 5,00 dtk, 30fps)
- Render 900x1600, encode naik 1080x1920 lanczos CRF17 preset slow.
- Script: `scene_pilot_eevee.py` + `make_overlay.py`; QC `qc-contact.jpg`
  (frame 5/75/145: label garis penunjuk tepat di barrel, ILUSTRASI 3D kecil
  pojok kanan atas, tidak menimpa apa pun).

## Upgrade yang diterapkan
- HDRI Poly Haven CC0 2K `kloppenheim_06_puresky` untuk cahaya + refleksi;
  latar kamera gelap bersih via Light Path (gaya referensi Zack D.).
- Tekstur PBR CC0 Poly Haven: `rocky_terrain_02` lantai,
  `metal_plate` platform/pin baja (diffuse+roughness+normal, data map
  Non-Color).
- Cat worn prosedural (noise warna+bump), bevel semua tepi kubus/silinder
  besar, key hangat + rim kuat belakang + fill dingin.
- Raytracing Eevee ON + Fast GI (ambient occlusion), AgX Medium High
  Contrast. Tanpa tebing strata/awan kartun v6.
- Satu label aktif garis penunjuk "3 SILINDER BOOM — piston memanjang,
  boom terangkat", ring highlight tipis, ILUSTRASI 3D kecil rapi.

## Waktu render terukur (900x1600, software GL, uji frame 70-72)
- TAA64 + raytracing: 1 frame selesai dalam ±4 menit termasuk build
  scene — dihentikan, jauh di atas batas 20 dtk/frame.
- TAA16 + raytracing: 54,1 / 41,4 / 43,2 dtk (rata2 46,3).
- TAA16 tanpa raytracing: 34,1 / 27,4 / 27,1 dtk (rata2 29,5).
- TAA8 + raytracing: 28,2 / 21,6 / 22,2 dtk (rata2 24,0) — masih >20.
- **TAA4 + raytracing (dipakai): 19,5 / 12,4 / 12,7 dtk; render penuh
  150 frame = 1.902,6 dtk (31,7 menit), rata2 12,7 dtk/frame.**
- Shadow Eevee tetap mati (tes v6 ±80 dtk/frame); bayangan kontak blob.
- Light probe bake tidak dipakai: Fast GI AO + HDRI sudah memberi bounce
  semu; bake probe di software GL belum teruji dan tidak dibutuhkan pilot.

## Estimasi full 78 detik
2.340 frame x 12,7 dtk = ±8,3 jam render satu antrean di 900x1600
TAA4+raytracing. Masuk akal render malam terjadwal; segmen cutaway lain
sekelas, segmen penuh dengan lebih banyak objek bisa lebih lambat.
Bandingkan v6 TAA1 720x1280 ±4,4 dtk/frame (±2,9 jam/78 dtk).

## Perbandingan jujur vs v6
Lebih baik: latar gelap bersih membuat silinder/boom paling menonjol,
refleksi chrome piston dan baja PBR terbaca nyata, lantai bertekstur
asli, tepi bevel menangkap highlight, warna lebih dalam, label lebih
rapi satu aktif. Jernih naik karena render 900x1600 + CRF17.
Masih kurang: tetap miniatur low-poly, bukan fotoreal; cat kuning masih
agak pucat kekuningan tanah; horizon lantai garis lurus keras di latar
gelap; figur sederhana; tanpa shadow asli kedalaman terbatas; TAA4
tepi masih sedikit aliasing dibanding TAA64 yang tidak terjangkau waktu.
Kesimpulan: jalur Eevee upgrade layak jadi standar visual berikutnya bila
eko menyetujui preview; keputusan upload/standar di eko.
