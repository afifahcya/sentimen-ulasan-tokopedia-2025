HASIL DATA ENGINEERING & EDA
Dataset awal: 65.543 baris x 10 kolom.
Missing value: product_variant = 38.794 (59,19%); kolom lain = 0.
Duplikat seluruh baris = 0; duplikat review_id = 0.
Tanggal: 2015-11-18 s.d. 2025-12-12.
Rating: 1=547 (0,83%); 2=251 (0,38%); 3=802 (1,22%); 4=2.418 (3,69%); 5=61.525 (93,87%).
Rating 1-3 = 1.600 ulasan (2,44%).
Catatan: label Negatif=rating 1-2, Netral=rating 3, Positif=rating 4-5 adalah aturan berbasis rating yang harus disepakati kelompok. Dataset ini berisi ulasan produk Tokopedia, bukan ulasan aplikasi Tokopedia.
Teks clean hanya normalisasi dasar; negasi seperti 'tidak', 'bukan', 'belum', 'kurang' sengaja dipertahankan.
