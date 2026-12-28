import streamlit as st
import pandas as pd

JUDUL_DASHBOARD = "Dashboard Analisis Sentimen Ulasan Produk Tokopedia 2025"
DATA_PATH = "data/error_analysis (2).csv"
TREN_PATH = "data/tren_ulasan_bulanan.csv"

st.set_page_config(page_title=JUDUL_DASHBOARD, layout="wide")
st.title(JUDUL_DASHBOARD)


@st.cache_data
def load_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


halaman = st.sidebar.radio(
    "Navigasi Halaman",
    ["Overview", "Tren Bulanan", "Error Analysis"],
)

try:
    df = load_csv(DATA_PATH)
except Exception as e:
    st.error(f"Gagal membaca `{DATA_PATH}`: {e}")
    st.stop()

df["is_error"] = df["sentiment"] != df["prediksi"]
total_sample = len(df)
jumlah_error = int(df["is_error"].sum())
akurasi_sample = (total_sample - jumlah_error) / total_sample * 100
avg_conf = float(df["keyakinan"].mean()) if "keyakinan" in df.columns else 0.0

# KPI Global
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Ulasan", "65.543")
c2.metric("Positif", "97,56%")
c3.metric("Netral", "1,22%")
c4.metric("Negatif", "1,22%")

st.divider()

if halaman == "Overview":
    st.subheader("Ringkasan Evaluasi Model (Sampel Error Analysis)")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Jumlah Sampel", f"{total_sample}")
    k2.metric("Salah Prediksi", f"{jumlah_error}")
    k3.metric("Akurasi Sampel", f"{akurasi_sample:.2f}%")
    k4.metric("Rata-rata Keyakinan", f"{avg_conf:.3f}")

    col_left, col_right = st.columns(2)
    with col_left:
        st.caption("Distribusi Sentimen Asli (`sentiment`)")
        st.bar_chart(df["sentiment"].value_counts(), width="stretch")
    with col_right:
        st.caption("Distribusi Prediksi Model (`prediksi`)")
        st.bar_chart(df["prediksi"].value_counts(), width="stretch")

elif halaman == "Tren Bulanan":
    st.subheader("Tren Ulasan Bulanan")
    try:
        df_tren = load_csv(TREN_PATH)
        st.dataframe(df_tren, width="stretch")
    except FileNotFoundError:
        st.info(
            "File `data/tren_ulasan_bulanan.csv` belum ada. "
            "Kalau file tren dari tim sudah tersedia, taruh di folder `data/` lalu refresh."
        )

else:
    st.subheader("Tabel Ulasan & Prediksi (Error Analysis)")

    st.sidebar.markdown("### Filter Data")
    ratings = sorted(df["rating"].dropna().unique().tolist())
    selected_ratings = st.sidebar.multiselect("Rating", ratings, default=ratings)

    sentiments = sorted(df["sentiment"].dropna().unique().tolist())
    selected_sentiments = st.sidebar.multiselect(
        "Sentimen Asli", sentiments, default=sentiments
    )

    min_conf = float(df["keyakinan"].min()) if "keyakinan" in df.columns else 0.0
    max_conf = float(df["keyakinan"].max()) if "keyakinan" in df.columns else 1.0
    conf_range = st.sidebar.slider(
        "Rentang Keyakinan",
        min_value=round(min_conf, 3),
        max_value=round(max_conf, 3),
        value=(round(min_conf, 3), round(max_conf, 3)),
    )
    only_errors = st.sidebar.checkbox("Hanya tampilkan yang salah prediksi", value=False)

    filtered = df[
        df["rating"].isin(selected_ratings)
        & df["sentiment"].isin(selected_sentiments)
        & (df["keyakinan"].between(conf_range[0], conf_range[1]))
    ]
    if only_errors:
        filtered = filtered[filtered["is_error"]]

    st.caption(f"Menampilkan {len(filtered)} dari {total_sample} baris.")

    st.markdown("**Matriks Perbandingan (`sentiment` vs `prediksi`)**")
    ct = pd.crosstab(filtered["sentiment"], filtered["prediksi"])
    st.dataframe(ct, width="stretch")

    st.markdown("**Detail Ulasan & Prediksi**")
    cols_show = [
        c
        for c in [
            "review_id",
            "rating",
            "sentiment",
            "prediksi",
            "keyakinan",
            "review_text",
        ]
        if c in filtered.columns
    ]
    st.dataframe(filtered[cols_show].head(50), width="stretch")