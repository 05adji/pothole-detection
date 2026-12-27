# Deteksi Lubang Jalan (Pothole Detection)

Sistem deteksi lubang jalan berbasis YOLO dari kamera ponsel yang dipasang di motor, lengkap dengan audit data, split anti-kebocoran, ekspor ONNX, dan demo inferensi.

## Status Proyek
- [x] Fase 0-1: Keputusan awal, struktur repo, dan lingkungan kerja
- [ ] Fase 2-5: Data publik, data sendiri, pelabelan, dan split anti-kebocoran
- [ ] Fase 6-8: Baseline, analisis error, dan eksperimen perbaikan
- [ ] Fase 9-13: Ekspor ONNX, video tracking, API/UI, Docker, dan deploy

## Hasil Kunci
*(Akan diisi tabel metrik lengkap dengan jumlah gambar dan kotak setelah Fase 7-8)*

## Keterbatasan (Limitations)
- Target pemakaian adalah ponsel yang dipasang di motor. Sebagian besar data latih (India, Japan) diambil dari mobil, dan data motor hanya dari China. Performa di jalan Indonesia belum diuji.
- Sistem adalah alat bantu pemantauan, bukan penentu keputusan keselamatan jalan.

## Menjalankan Tahap Data (Fase 2)
```bash
pip install -r requirements.txt
python -m pytest -q
python -m src.download   # India, Japan, China_MotorBike dari RDD2022
python -m src.convert    # anotasi ke format YOLO
python -m src.audit      # laporan dan lembar contoh di eval/audit/
```
Di Google Colab, buka `notebooks/01_data_audit.ipynb`.

Lisensi dan atribusi data ada di `data/README.md`.
