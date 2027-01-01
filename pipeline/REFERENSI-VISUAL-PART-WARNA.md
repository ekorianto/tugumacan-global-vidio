# Referensi visual: detail part jelas + warna part membedakan penjelasan

Keputusan eko 1 Jan 2027 21:11 WIB atas referensi excavator Exca Utama:
"visual detail nya jelas bisa buat kita untuk jadi referensi bagus dan
masukan di repo. Detail part nya bagus dan ada warna part nya untuk
mengetahui penjelasan".

Terapkan pola/formatnya saja. Jangan menyalin teks, caption, visual persis,
atau urutan kalimat referensi. Naskah dan visual selalu orisinal.
Dokumen ini pelengkap `REFERENSI-FAKTA-MENARIK-TV.md` (hook paradoks,
rangka transparan, problem-then-solved) dan `RISET-VISUAL-NYATA-JERNIH.md`
(Eevee upgrade: HDRI + PBR + bevel + raytracing, latar gelap bersih).

## Pola yang diterapkan

- Hook pertanyaan kekuatan di detik pertama: mesin terlihat bekerja penuh,
  lalu pertanyaan kenapa bagian itu bisa sekuat itu. Penonton menebak
  jawabannya bukan besi semata.
- "Intip isi": setelah hook, kamera masuk / bodi dibuka / cutaway, supaya
  penonton melihat mekanisme di dalam, bukan hanya luar mesin.
- Rantai sebab satu arah, satu langkah membuka langkah berikutnya:
  diesel → pompa → oli bertekanan → silinder → batang piston → gerakan.
  Setiap mata rantai ditunjukkan bergerak saat disebutkan, urut, tidak
  melompat.
- Tiap silinder ditunjuk satu-satu dengan fungsinya: silinder boom
  mengangkat boom, silinder arm menggerakkan arm/stick, silinder bucket
  memutar bucket. Satu part aktif per kalimat, part lain meredup.
- Penutup merangkum rantai dalam satu kalimat ("ototnya adalah oli
  bertekanan") lalu loop ke hook + pertanyaan/follow CTA.

## Aturan warna part (inti referensi ini)

Warna adalah bahasa penjelasan, bukan dekorasi. Warna yang sama berarti
fungsi yang sama di semua segmen dan semua video berikutnya:

| Elemen | Warna | Makna |
|---|---|---|
| Oli jalur tekanan (pompa → silinder) | Merah menyala, mengalir/berdenyut | Tekanan mendorong |
| Oli jalur balik (silinder → tangki) | Biru | Tekanan lepas, kembali |
| Silinder boom | Oranye | Mengangkat boom |
| Silinder arm/stick | Hijau toska | Menggerakkan arm |
| Silinder bucket | Ungu/magenta | Memutar bucket |
| Piston + batang chrome | Chrome mengilap, highlight bergerak | Bagian yang terdorong keluar/masuk |
| Pompa | Kuning emas berdenyut saat bekerja | Sumber tekanan |
| Mesin diesel | Abu gelap + aksen hangat saat menyala | Sumber tenaga putar |
| Part tidak aktif | Warna asli mesin, lebih redup/desaturasi | Latar, bukan fokus |

- Part yang sedang dijelaskan: warna penuh + sedikit emissive/glow +
  label aktif. Part lain tetap terlihat tapi redup, supaya mata tidak
  berebut.
- Aliran oli ditunjukkan bergerak (panah/partikel/gradien berjalan di
  selang transparan), merah masuk satu sisi piston, biru keluar sisi lain,
  arah aliran selalu sesuai arah gerakan piston saat itu.
- Warna label = warna part-nya. Garis penunjuk dari label menyentuh titik
  part yang tepat, satu label aktif saja, label hilang sebelum label
  berikutnya muncul.
- Jangan ganti arti warna di tengah video atau antar video. Bila topik
  baru butuh warna baru, tambahkan ke tabel ini dulu sebelum produksi.

## Cutaway dan transparansi

- Bodi/rangka dibuat transparan atau dibelah (cutaway) tepat saat bagian
  dalam dijelaskan: silinder dibelah supaya piston, seal, dan ruang oli
  merah/biru terlihat mendorong.
- Transisi utuh → transparan → utuh lagi di akhir segmen, supaya penonton
  tetap paham posisi part di mesin aslinya.
- Selang hidrolik semi-transparan saat aliran oli dijelaskan, solid lagi
  setelahnya.

## Gabungan 10 langkah detail (referensi Kukuh Arif Saputra)

Eko juga menunjuk teknik detail bertahap supaya hasil nyata dan hidup.
Terapkan sebagai checklist scene sebelum render, bukan prompt asal:

1. Model detail: bentuk part sesuai aslinya, proporsi dan sambungan benar.
2. Base color pas: warna dasar tiap material ditentukan, bukan abu default.
3. Normal map / tekstur kasar: permukaan timbul, tidak mulus plastik.
4. Pantulan: permukaan basah/logam memantulkan cahaya lingkungan (HDRI).
5. Genangan/refleksi lantai bila relevan: objek terpantul di lantai.
6. Cahaya hangat: key light hangat + rim light memisahkan objek dari latar.
7. Keramaian hidup: figur pekerja, kendaraan latar, elemen skala manusia.
8. Kabut tipis / atmosfer: kedalaman, latar tidak datar.
9. Low angle untuk momen megah/hook, kamera sejajar part untuk penjelasan.
10. Glow lampu + latar agak blur: fokus mata ke part aktif, latar mundur.

Di Blender checklist ini berarti: HDRI Poly Haven CC0, tekstur PBR CC0,
bevel semua tepi, raytracing Eevee + Fast GI, volumetrik tipis bila waktu
render mengizinkan, depth of field ringan. Ukur detik/frame dulu sebelum
render penuh; kompromi setting dicatat jujur di laporan produksi.

## Penerapan wajib

- Excavator v7: rantai diesel → pompa → oli merah/biru → tiga silinder
  berwarna beda ditunjuk satu-satu (boom/arm/bucket), cutaway silinder
  dengan piston terlihat, label sewarna part, satu label aktif.
- Semua video global berikutnya: tabel warna di atas, satu part aktif,
  aliran/energi berwarna konsisten, cutaway saat isi dijelaskan,
  checklist 10 langkah detail sebelum render.
- Tetap: dua versi visual sama (EN Shorts, ID TikTok/Reels/Facebook),
  subtitle kata berjalan, suara Edge neural jeda koma/titik, ILUSTRASI 3D
  kecil rapi, hook paradoks/pertanyaan di detik pertama, penutup loop +
  CTA. Upload hanya setelah persetujuan eko atas preview.
