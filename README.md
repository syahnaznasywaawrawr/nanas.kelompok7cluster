# Retail Location Intelligence — Streamlit | Kelompok 7

Dashboard K-Means Balanced (K=3), snapshot 2025. Menggunakan dataset dan parameter model rekonstruksi yang sama dengan paket GitHub Pages sebelumnya; tidak ada training ulang.

## Deploy pada Streamlit Community Cloud
1. Ekstrak ZIP, unggah semua file dan folder ke root repository GitHub. Tim harus menyetujui publikasi data. Jika menggunakan repo lama, timpa `requirements.txt` dengan versi ini; file HTML/JS lama boleh dipertahankan agar GitHub Pages tetap berjalan.
2. Pastikan `streamlit_app.py`, `cluster_model.py`, `requirements.txt`, dan folder `data` berada di root, bukan di folder bersarang. `.streamlit/config.toml` adalah tema opsional.
3. Buka https://share.streamlit.io/deploy dan isi repository `syahnaznasywaawrawr/nas.kelompok7cluster`, branch `main`, main file path `streamlit_app.py`. App URL opsional, misalnya `kelompok7-retail-clustering` jika tersedia.
4. Deploy. Jika gagal, periksa log dan pastikan semua file terunggah serta requirements sudah diganti. Tidak diperlukan API key.

## Menjalankan lokal
```sh
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```
## Pengujian model
```sh
python test_model.py
```
## Catatan
- 7.173 kota; C0=332, C1=1.477, C2=5.364; silhouette 0.3708 dari model rekonstruksi sebelumnya.
- Inferensi menggunakan log1p, RobustScaler tersimpan, akar bobot, serta centroid tersimpan. Tidak memerlukan scikit-learn untuk inferensi.
- Skor kota aktual menggunakan nilai tersimpan; skor simulasi menggunakan empirical midrank terhadap referensi tetap dan dapat sedikit berbeda dari rank asli notebook.
- Hanya clustering, bukan shortlist 83 kota hasil integrasi model. RS/OS bukan probabilitas atau profit; data FBI belum terverifikasi batas yurisdiksi dan coverage-nya.
- Model Python diuji terhadap seluruh label dataset deployment sebelumnya; source code berhasil dikompilasi. Runtime Streamlit dan deployment cloud belum diuji karena Streamlit tidak terpasang pada lingkungan pengujian.
