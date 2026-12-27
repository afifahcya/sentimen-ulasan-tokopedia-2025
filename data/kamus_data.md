# Kamus Data — Tokopedia Product Reviews 2025

## Ringkasan Sumber Data
- **Nama Dataset:** Tokopedia Product Reviews 2025
- **Pembuat:** Salman Abdurrahman (diambil Desember 2025)
- **Sumber:** Kaggle — https://www.kaggle.com/datasets/salmanabdu/tokopedia-product-reviews-2025
- **DOI:** `10.34740/KAGGLE/DS/8992580`
- **Lisensi:** MIT (keperluan edukasi dan riset)
- **Catatan Kolom Awal:** File input proyek (`tokopedia_product_reviews_2025-selected-columns.csv`, 22,61 MB / 21,56 MiB, UTF-8) merupakan subset **10 kolom** dari versi asli Kaggle (13 kolom). Tiga kolom asli yang tidak disertakan sejak tahap awal adalah `sold_count`, `shop_id`, dan `sentiment_label`.
- **Ukuran Awal (Ara):** 65.543 baris × 10 kolom (5.521 `product_id` unik; rentang tanggal `2015-11-18` s.d. `2025-12-12`; harga Rp100 – Rp99.999.000).
- **Ukuran Akhir Siap Model (Ratu):** 65.476 baris × 15 kolom (67 baris terbuang — 64 Positif, 2 Negatif, 1 Netral — karena berisi murni emoji/simbol di luar kamus normalisasi sehingga kosong setelah pembersihan).
- **Folder `data/split_data/`:** Berisi `test_reviews.csv`, `X_train_tfidf.npz`, `X_test_tfidf.npz`, `y_train.csv`, dan `y_test.csv` di GitHub (`train_reviews.csv` disimpan di Google Drive karena >25 MB).
- **Tautan CSV Besar (Google Drive):** *(tempel tautan folder Google Drive kelompok di sini — berisi `tokopedia_reviews_clean_for_modeling.csv`, `reviews_preprocessed.csv`, dan `train_reviews.csv`)*

## Audit Kualitas Data Awal
- **Missing Value:** Hanya kolom `product_variant` = 38.794 baris (59,19%), diisi `"Tidak diketahui"`. Kolom lain = 0.
- **Duplikat:** Seluruh baris = 0; `review_id` = 0.
- **Teks Kosong / Tanggal NaT:** 0.

## Daftar Kolom (10 Kolom Input + 5 Kolom Turunan)

| No | Nama Kolom | Tahap | Tipe Data | Deskripsi |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `review_text` | Input Awal | Teks (`object`) | Isi mentah ulasan produk (termasuk tanda baca & emoji asli) |
| 2 | `review_date` | Input Awal | Tanggal (`datetime`) | Tanggal ulasan dikirim (`YYYY-MM-DD`, rentang 18 Nov 2015 – 12 Des 2025) |
| 3 | `review_id` | Input Awal | Integer (`int64`) | ID unik setiap ulasan (rujukan *error analysis* & M2) |
| 4 | `product_name` | Input Awal | Teks (`object`) | Nama lengkap produk di Tokopedia |
| 5 | `product_category` | Input Awal | Kategorikal (`object`) | 6 kategori: *Makanan & Minuman*, *Olahraga*, *Pertukangan*, *Kesehatan*, *Handphone & Tablet*, *Elektronik* |
| 6 | `product_variant` | Input Awal | Teks (`object`) | Varian produk; 38.794 nilai kosong (59,19%) diisi `"Tidak diketahui"` |
| 7 | `product_price` | Input Awal | Numerik (`int64`) | Harga produk dalam Rupiah (Rp100 – Rp99.999.000) |
| 8 | `product_url` | Input Awal | Teks URL (`object`) | Tautan halaman produk di Tokopedia |
| 9 | `product_id` | Input Awal | Integer (`int64`) | ID unik produk (5.521 produk unik) |
| 10 | `rating` | Input Awal | Integer (`int64`) | Rating bintang 1–5 dari pelanggan (**tidak digunakan sebagai fitur X**) |
| 11 | `review_month` | Turunan (Ara) | String (`YYYY-MM`) | Periode bulan ulasan untuk agregasi tren bulanan |
| 12 | `sentiment` | Turunan (Ara) | Kategorikal | Label target 3 kelas berbasis rating: `Positif` (4–5), `Netral` (3), `Negatif` (1–2) |
| 13 | `review_text_clean` | Turunan (Ara) | Teks | Pembersihan dasar (lowercase, hapus URL/simbol) dengan menjaga kata negasi |
| 14 | `clean_pre` | Turunan (Ratu) | Teks | Hasil decode HTML, normalisasi emoji (`emo_*`), normalisasi slang, & stopword removal (menjaga `tidak`, `bukan`, `kurang`, `belum`, `jangan`) |
| 15 | `clean_text` | Turunan (Ratu) | Teks | Hasil akhir setelah stemming Sastrawi — input utama ekstraksi TF-IDF |

## Distribusi Kelas & Catatan Anti-Leakage
- **Pada data bersih Ara (65.543 baris):** `Positif` 63.943 (97,56%), `Netral` 802 (1,22%), `Negatif` 798 (1,22%) — total bintang 1–3 = 1.600 (2,44%).
- **Pada data preprocessed Ratu (65.476 baris):** `Positif` 63.879 (97,56%), `Netral` 801 (1,22%), `Negatif` 796 (1,22%) — total bintang 1–3 = 1.597 (2,44%).
- **Catatan Pemodelan:** Fitur `X` hanya berasal dari TF-IDF kolom `clean_text`; kolom `rating` tidak dimasukkan ke `X`. Pembagian `train_test_split` (80:20, `stratify=y`, `random_state=42`) dilakukan **sebelum** `fit_transform` TF-IDF (`ngram_range=(1, 2)`, `min_df=2`, `max_features=20000`, `sublinear_tf=True`).
- **Catatan Kompatibilitas Library:** `tfidf_vectorizer.joblib` dibuat dengan `scikit-learn 1.10.0`.
- **Catatan Objek Data:** Dataset berisi ulasan **produk** di Tokopedia (bukan ulasan aplikasi Tokopedia di Play Store/App Store).

## Sitasi APA
Abdurrahman, S. (2025). *Tokopedia Product Reviews 2025* [Data set]. Kaggle. https://doi.org/10.34740/KAGGLE/DS/8992580