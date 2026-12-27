"""
DATA ENGINEERING & EDA
Dataset: tokopedia_product_reviews_2025-selected-columns.csv

Jalankan:
    pip install pandas numpy matplotlib
    python data_engineering_eda.py

Output disimpan dalam folder hasil_data_engineer_eda.
Catatan label sentimen berbasis rating adalah aturan operasional yang perlu
disepakati seluruh kelompok, bukan label sentimen asli dari dataset.
"""
from pathlib import Path
import re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
FILE_CSV = BASE_DIR / "tokopedia_product_reviews_2025-selected-columns.csv"
OUTPUT_DIR = BASE_DIR / "hasil_data_engineer_eda"
OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(FILE_CSV)
print("Ukuran data awal:", df.shape)
print("\nKolom:", df.columns.tolist())

# 1. Pemeriksaan kualitas data
quality = pd.DataFrame({
    "missing": df.isna().sum(),
    "missing_percent": (df.isna().mean() * 100).round(2),
    "dtype_awal": df.dtypes.astype(str)
})
quality.to_csv(OUTPUT_DIR / "data_quality.csv", index=True)

print("\nMissing value:")
print(quality)
print("\nDuplikat seluruh baris:", df.duplicated().sum())
if "review_id" in df.columns:
    print("Duplikat review_id:", df["review_id"].duplicated().sum())

# 2. Pembersihan dan standarisasi
df["review_text"] = df["review_text"].fillna("").astype(str)
df["review_text"] = df["review_text"].str.replace(r"\s+", " ", regex=True).str.strip()

df["review_date"] = pd.to_datetime(df["review_date"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
df["product_price"] = pd.to_numeric(df["product_price"], errors="coerce")

# Hapus duplikat berdasarkan ID ulasan jika ID tersedia
if "review_id" in df.columns:
    df = df.drop_duplicates(subset=["review_id"], keep="first")
else:
    df = df.drop_duplicates()

# Baris tanpa teks atau tanggal tidak dapat dipakai untuk analisis teks/tren
df = df[df["review_text"].ne("") & df["review_date"].notna()].copy()

# Kolom varian banyak yang kosong; dipertahankan dan diberi penanda
if "product_variant" in df.columns:
    df["product_variant"] = df["product_variant"].fillna("Tidak diketahui")

# 3. Fitur turunan untuk EDA dan tim modeling
df["review_month"] = df["review_date"].dt.to_period("M").astype(str)

# Aturan label berbasis rating untuk tugas 3 kelas:
# 1-2 = Negatif, 3 = Netral, 4-5 = Positif
def rating_to_sentiment(value):
    if pd.isna(value):
        return np.nan
    if value in [1, 2]:
        return "Negatif"
    if value == 3:
        return "Netral"
    if value in [4, 5]:
        return "Positif"
    return np.nan

df["sentiment"] = df["rating"].apply(rating_to_sentiment)

# Teks bersih untuk diserahkan ke tim NLP.
# Tidak menghapus kata "tidak", "bukan", "belum", "kurang" karena penting untuk negasi.
df["review_text_clean"] = (
    df["review_text"].str.lower()
    .str.replace(r"http\S+|www\.\S+", " ", regex=True)
    .str.replace(r"[^a-zA-ZÀ-ÿ0-9\s]", " ", regex=True)
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

# 4. Simpan dataset siap pakai dan subset ulasan rating rendah
df.to_csv(OUTPUT_DIR / "tokopedia_reviews_clean_for_modeling.csv", index=False)
df[df["rating"].isin([1, 2, 3])].to_csv(
    OUTPUT_DIR / "ulasan_rating_1_sampai_3_untuk_analisis_keluhan.csv", index=False
)

# 5. Ringkasan EDA
rating_dist = df["rating"].value_counts(dropna=False).sort_index().rename_axis("rating").reset_index(name="jumlah")
rating_dist["persentase"] = (rating_dist["jumlah"] / len(df) * 100).round(2)
rating_dist.to_csv(OUTPUT_DIR / "distribusi_rating.csv", index=False)

sentiment_dist = df["sentiment"].value_counts().rename_axis("sentiment").reset_index(name="jumlah")
sentiment_dist["persentase"] = (sentiment_dist["jumlah"] / len(df) * 100).round(2)
sentiment_dist.to_csv(OUTPUT_DIR / "distribusi_sentimen.csv", index=False)

monthly = df.groupby("review_month").agg(
    total_ulasan=("review_id", "count"),
    ulasan_rating_1_3=("rating", lambda x: x.isin([1, 2, 3]).sum())
).reset_index()
monthly.to_csv(OUTPUT_DIR / "tren_ulasan_bulanan.csv", index=False)

category = df.groupby("product_category").agg(
    total_ulasan=("review_id", "count"),
    ulasan_rating_1_3=("rating", lambda x: x.isin([1, 2, 3]).sum())
).reset_index()
category["persentase_rating_1_3"] = (
    category["ulasan_rating_1_3"] / category["total_ulasan"] * 100
).round(2)
category = category.sort_values("ulasan_rating_1_3", ascending=False)
category.to_csv(OUTPUT_DIR / "keluhan_per_kategori.csv", index=False)

# Statistik teks untuk gambaran awal
df["panjang_teks_karakter"] = df["review_text_clean"].str.len()
df[["panjang_teks_karakter"]].describe().to_csv(OUTPUT_DIR / "statistik_panjang_ulasan.csv")

# 6. Visualisasi EDA
plt.figure(figsize=(7, 4))
df["rating"].value_counts().sort_index().plot(kind="bar")
plt.title("Distribusi Rating Ulasan")
plt.xlabel("Rating")
plt.ylabel("Jumlah ulasan")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "distribusi_rating.png", dpi=150)
plt.close()

plt.figure(figsize=(8, 4))
monthly.plot(x="review_month", y=["total_ulasan", "ulasan_rating_1_3"], kind="line", marker="o")
plt.title("Tren Ulasan Bulanan")
plt.xlabel("Bulan")
plt.ylabel("Jumlah ulasan")
plt.xticks(rotation=60)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "tren_ulasan_bulanan.png", dpi=150)
plt.close()

plt.figure(figsize=(8, 4))
category.sort_values("ulasan_rating_1_3").plot(
    x="product_category", y="ulasan_rating_1_3", kind="barh", legend=False
)
plt.title("Jumlah Ulasan Rating 1–3 per Kategori")
plt.xlabel("Jumlah ulasan rating 1–3")
plt.ylabel("Kategori produk")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "keluhan_per_kategori.png", dpi=150)
plt.close()

print("\n=== RINGKASAN EDA ===")
print("Jumlah baris setelah cleaning:", len(df))
print("Rentang tanggal:", df["review_date"].min(), "s.d.", df["review_date"].max())
print("Jumlah ulasan rating 1-3:", df["rating"].isin([1,2,3]).sum())
print("Persentase rating 1-3:", round(df["rating"].isin([1,2,3]).mean()*100, 2), "%")
print("\nDistribusi sentimen:")
print(sentiment_dist.to_string(index=False))
print("\nKeluhan per kategori:")
print(category.to_string(index=False))
print("\nSemua output tersimpan di:", OUTPUT_DIR)
