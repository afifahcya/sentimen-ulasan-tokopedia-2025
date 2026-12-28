# Analisis Sentimen Ulasan Produk Tokopedia 2025

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Scikit-Learn](https://img.shields.io/badge/Scikit_Learn-1.10.0-orange)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Course](https://img.shields.io/badge/UMB-Sains_Data_W152500014-green)

Mini Project P15 Kelompok 2, Mata Kuliah Sains Data (W152500014), Program Studi Teknik Informatika, Universitas Mercu Buana.

## 1. Business Problem
Tim produk dan operasional e-commerce kesulitan membaca serta memetakan sumber keluhan utama secara manual dari ribuan ulasan pelanggan berbintang 1–3. Proyek ini membangun klasifikasi sentimen 3 kelas (`Positif`, `Netral`, `Negatif`) berbasis TF-IDF untuk mengidentifikasi kata kunci keluhan utama dan menyajikannya dalam dashboard interaktif agar prioritas perbaikan produk lebih terarah.

## 2. Dataset & Temuan Awal
- **Sumber:** Kaggle — *Tokopedia Product Reviews 2025* (DOI: `10.34740/KAGGLE/DS/8992580`, lisensi MIT)
- **Data Pipeline:** 65.543 baris × 10 kolom (input) → 65.476 baris × 15 kolom (siap modeling) | Rentang: `2015-11-18` s.d. `2025-12-12`
- **Ketimpangan Kelas (data siap model, N = 65.476):** `Positif` 63.879 (97,56%) | `Netral` 801 (1,22%) | `Negatif` 796 (1,22%) — metrik evaluasi utama: **F1-Macro**
- **Kategori Keluhan Tertinggi (rating 1–3, N = 65.543):** *Makanan & Minuman* terbanyak (554 ulasan; 3,10%), *Olahraga* persentase tertinggi (506 ulasan; 3,24%)
- **Top 5 TF-IDF Negatif:** `tidak` (0,0796), `kirim` (0,0246), `sudah` (0,0231), `barang` (0,0230), `saya` (0,0228)
- **Kamus Data lengkap:** lihat [`data/kamus_data.md`](data/kamus_data.md)
- **Environment:** `scikit-learn==1.10.0` (disamakan untuk `tfidf_vectorizer.joblib`, `model_logreg.joblib`, dan `dashboard/requirements.txt`)
- **File Besar (>25 MB di Google Drive):** [Folder Google Drive Kelompok 2](https://drive.google.com/drive/folders/1CLCOJ-CzyrOrtQZuH3U6BRCKy4_BUX8J?usp=sharing) — berisi `train_reviews.csv` (29,2 MB) dan `reviews_preprocessed.csv` asli (versi kompres `data/reviews_preprocessed.csv.gz` tersedia di repo)

## 3. Key Results
Evaluasi pada **13.096 data uji** (159 Negatif, 160 Netral, 12.777 Positif):

| Model | F1-Macro | Accuracy | Recall Negatif | Recall Netral |
| :--- | :---: | :---: | :---: | :---: |
| Multinomial Naive Bayes (`alpha=0.01`) | 0,521 | 0,978 | 28,9% | 12,5% |
| **LogReg balanced (`C=10`)** | **0,539** | **0,962** | **52,8%** | **29,4%** |

Model **LogReg balanced (`C=10`)** dipilih karena menghasilkan **F1-Macro tertinggi** dan menangkap keluhan kelas minoritas jauh lebih baik (499 salah prediksi / 3,81%).

> Status: Menunggu revisi final `model_logreg.joblib` (`random_state=42`, `scikit-learn 1.10.0`) dari Jacqualine & tautan dashboard publik dari Aliyya.

## 4. Repository Structure
```text
├── data/
│   ├── split_data/
│   │   ├── test_reviews.csv
│   │   ├── X_test_tfidf.npz
│   │   ├── X_train_tfidf.npz
│   │   ├── y_test.csv
│   │   └── y_train.csv          # train_reviews.csv (29,2 MB) disimpan di Google Drive
│   ├── kamus_data.md
│   ├── README_ringkasan.txt
│   ├── data_quality.csv
│   ├── distribusi_rating.csv
│   ├── distribusi_sentimen.csv
│   ├── error_analysis.csv
│   ├── keluhan_per_kategori.csv
│   ├── model_logreg.joblib
│   ├── reviews_preprocessed.csv.gz
│   ├── statistik_panjang_ulasan.csv
│   ├── tfidf_vectorizer.joblib
│   ├── tokopedia_product_reviews_2025-selected-columns.csv
│   ├── top_tfidf.csv
│   ├── tren_ulasan_bulanan.csv
│   └── ulasan_rating_1_sampai_3_untuk_analisis_keluhan.csv
├── notebook/
│   ├── data_engineering_eda.py
|   ├── 01_cleaning_eda.ipynb
│   ├── 02_preprocessing_tfidf.ipynb
│   ├── 03_modeling_error_analysis.ipynb       # dalam proses (Jacqualine)
│   └── kelompok2_sentimen_tokopedia_final.ipynb  # dalam proses notebook gabungan akhir
├── dashboard/
│   ├── app.py                                 # dalam proses (Aliyya)
│   └── requirements.txt                       # dalam proses (Aliyya)
├── report/
│   ├── distribusi_rating.png
│   ├── keluhan_per_kategori.png
│   ├── tren_ulasan_bulanan.png
│   └── artikel_ilmiah.pdf                     # dalam proses (Revaliza)
├── slides/
│   └── pitch_deck.pdf                         # dalam proses (Revaliza)
└── README.md
```

## 5. How to Run
```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

## 6. Contributors & Roles
- **Afifah** — Project Lead & Data Governance
- **Brananti Ratuasty** — Data Engineer & EDA
- **Naisyila Ratu Iklimah** — Text Preprocessing & TF-IDF
- **Jacqualine Angeline Manupasak** — Machine Learning Modeler
- **Aliyya Akbarina Bracilla** — Dashboard Developer
- **Revaliza Asmaul Fitri** — Scientific Writer & Pitch Deck
