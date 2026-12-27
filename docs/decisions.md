# Catatan Keputusan Proyek (Fase 0)
- **Tanggal:** 14 Desember 2026
- **Lingkup:** Deteksi 1 kelas (`pothole`) dengan bounding box + tracking video.
- **Sudut kamera target:** Ponsel dipegang saat berjalan.
- **Unit grup split:** Per lokasi (anti-kebocoran data).
- **Metrik prioritas:** Precision (menekan deteksi palsu).
- **Platform GPU:** Google Colab (terverifikasi: Tesla T4 15 GB).

## Catatan Fase 2 (27 Desember 2026)
- **Cakupan:** versi inti dulu (data, baseline, analisis error, ekspor ONNX, demo sederhana).
- **Data latih:** data publik RDD2022 (India, Japan), hanya kelas D40.
- **Ambang precision:** dikunci setelah baseline, dipilih dari data validasi sebelum menyentuh data uji. Recall selalu dilaporkan bersamanya.
- **Perubahan asumsi sudut kamera:** dari pencarian awal belum ditemukan dataset publik dengan sudut ponsel dipegang sambil berjalan. Data latih berasal dari kamera di kendaraan, sehingga performa untuk pejalan kaki belum bisa diklaim tanpa data uji sendiri.
- **Split:** ditunda sampai audit selesai. RDD2022 diduga tidak menyertakan ID lokasi per foto, sehingga split "per lokasi" mungkin tidak bisa diterapkan.

## Perubahan Sudut Kamera (27 Desember 2026)
- **Keputusan:** ponsel dipasang di holder motor. Ini menggantikan "ponsel dipegang saat berjalan" dari Fase 0.
- **Alasan:** survei kondisi jalan umumnya memakai kamera di kendaraan, dan data publik yang ditemukan juga dari kendaraan.
- **Data latih:** ditambah subset China_MotorBike dari RDD2022.
- **Fungsi tracking:** menghitung satu lubang sekali saja di video.
