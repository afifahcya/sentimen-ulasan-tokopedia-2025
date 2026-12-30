import streamlit as st
import pandas as pd
import altair as alt

def render_tren_bulanan():
  st.subheader("Tren Ulasan & Keluhan Bulanan")
  try:
    df_tren = pd.read_csv(TREN_PATH)
  except Exception as e:
    st.warning(f"Gagal memuat {TREN_PATH}: {e}")
    return

  if df_tren.empty:
    st.info("Data tren bulanan masih kosong.")
    return

  df_tren = df_tren.sort_values("review_month").copy()
  df_tren["total_ulasan"] = pd.to_numeric(df_tren["total_ulasan"], errors="coerce").fillna(0)
  df_tren["ulasan_rating_1_3"] = pd.to_numeric(df_tren["ulasan_rating_1_3"], errors="coerce").fillna(0)

  peak_total = df_tren.loc[df_tren["total_ulasan"].idxmax()]
  peak_keluhan = df_tren.loc[df_tren["ulasan_rating_1_3"].idxmax()]

  k1, k2, k3 = st.columns(3)
  k1.metric("Rentang Periode", f"{df_tren['review_month'].iloc[0]} s/d {df_tren['review_month'].iloc[-1]}")
  k2.metric("Puncak Total Ulasan", f"{int(peak_total['total_ulasan'])}", f"{peak_total['review_month']}")
  k3.metric("Puncak Keluhan (1-3)", f"{int(peak_keluhan['ulasan_rating_1_3'])}", f"{peak_keluhan['review_month']}")

  df_melt = df_tren.melt(
      id_vars="review_month",
      value_vars=["total_ulasan", "ulasan_rating_1_3"],
      var_name="Kategori",
      value_name="Jumlah",
  )

  chart_tren = (
      alt.Chart(df_melt)
      .mark_line(point=True)
      .encode(
          x=alt.X("review_month:N", title="Bulan (YYYY-MM)"),
          y=alt.Y("Jumlah:Q", title="Jumlah Ulasan"),
          color=alt.Color("Kategori:N", title="Kategori"),
          tooltip=["review_month", "Kategori", "Jumlah"],
      )
      .properties(height=340)
  )
  st.altair_chart(chart_tren, width="stretch")
  st.caption("Keluhan dihitung dari ulasan rating 1–3.")

  with st.expander("Lihat Tabel Tren Bulanan", expanded=False):
    st.dataframe(df_tren, width="stretch", hide_index=True)


JUDUL_DASHBOARD = "Dashboard Analisis Sentimen Ulasan Produk Tokopedia 2025"
DATA_PATH = "data/error_analysis.csv"
TREN_PATH = "data/tren_ulasan_bulanan.csv"

st.set_page_config(page_title=JUDUL_DASHBOARD, layout="wide")

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
      html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
      .stApp { background-color: #FCE6EC; }
      [data-testid="stSidebar"] {
        background-color: #F8D0DC !important;
        min-width: 200px !important;
        max-width: 200px !important;
      }
      [data-testid="stMetric"], div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFF6F8;
        border: 1px solid #F2C6D4;
        border-radius: 8px;
        padding: 10px 12px;
      }
      h1, h2, h3 { color: #8C1C4A; }
      .stButton > button {
        background-color: #C2185B;
        color: #FFFFFF;
        border-radius: 8px;
        border: none;
      }
    </style>
    """,
    unsafe_allow_html=True,
)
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

if {"sentiment", "prediksi"}.issubset(df.columns):
    df["is_error"] = df["sentiment"] != df["prediksi"]
else:
    st.warning("CSV lokal ini belum punya kolom 'sentiment' & 'prediksi' (mode preview UI).")
    df["is_error"] = False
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
        if "sentiment" in df.columns and df["sentiment"].notna().any():
          s_counts = df["sentiment"].value_counts().reset_index()
          s_counts.columns = ["sentiment", "jumlah"]
          chart_s = (
              alt.Chart(s_counts)
              .mark_bar()
              .encode(
                  x=alt.X("sentiment:N", title="Sentimen"),
                  y=alt.Y("jumlah:Q", title="Jumlah", scale=alt.Scale(domainMax=int(s_counts["jumlah"].max() * 1.12), nice=True)),
                  tooltip=["sentiment", "jumlah"],
              )
              .properties(height=300)
          )
          st.altair_chart(chart_s, width="stretch")
        else:
          st.info("Kolom `sentiment` kosong pada data/filter saat ini.")

        with col_right:
            st.caption("Distribusi Prediksi Model (`prediksi`)")
            if "prediksi" in df.columns and df["prediksi"].notna().any():
                p_counts = df["prediksi"].value_counts().reset_index()
                p_counts.columns = ["prediksi", "jumlah"]
                chart_p = (
                    alt.Chart(p_counts)
                    .mark_bar()
                    .encode(
                        x=alt.X("prediksi:N", title="Prediksi"),
                        y=alt.Y("jumlah:Q", title="Jumlah", scale=alt.Scale(domainMax=int(p_counts["jumlah"].max() * 1.12), nice=True)),
                        tooltip=["prediksi", "jumlah"],
                    )
                    .properties(height=300)
                )
                st.altair_chart(chart_p, width="stretch")
            else:
                st.info("Kolom `prediksi` belum ada di CSV lokal ini.")
if halaman == "Tren Bulanan":
  st.subheader("Tren Ulasan Bulanan")
  try:
    df_tren = load_csv(TREN_PATH)
    if df_tren.empty:
      st.info("Data tren bulanan masih kosong.")
    else:
      df_tren = df_tren.sort_values("review_month").copy()
      for col in ["total_ulasan", "ulasan_rating_1_3"]:
        if col in df_tren.columns:
          df_tren[col] = pd.to_numeric(df_tren[col], errors="coerce").fillna(0)

      peak_total = df_tren.loc[df_tren["total_ulasan"].idxmax()]
      peak_keluhan = df_tren.loc[df_tren["ulasan_rating_1_3"].idxmax()]

      k1, k2, k3 = st.columns(3)
      k1.metric("Periode", f"{df_tren['review_month'].iloc[0]} – {df_tren['review_month'].iloc[-1]}")
      k2.metric("Puncak Total Ulasan", f"{int(peak_total['total_ulasan'])}", f"{peak_total['review_month']}")
      k3.metric("Puncak Keluhan (1-3)", f"{int(peak_keluhan['ulasan_rating_1_3'])}", f"{peak_keluhan['review_month']}")

      df_melt = df_tren.melt(
          id_vars="review_month",
          value_vars=[c for c in ["total_ulasan", "ulasan_rating_1_3"] if c in df_tren.columns],
          var_name="Kategori",
          value_name="Jumlah",
      )
      chart_tren = (
          alt.Chart(df_melt)
          .mark_line(point=True)
          .encode(
              x=alt.X("review_month:N", title="Bulan (YYYY-MM)"),
              y=alt.Y("Jumlah:Q", title="Jumlah Ulasan"),
              color=alt.Color("Kategori:N", title="Kategori"),
              tooltip=["review_month", "Kategori", "Jumlah"],
          )
          .properties(height=340)
      )
      st.altair_chart(chart_tren, width="stretch")
      st.caption("Keluhan dihitung dari ulasan rating 1–3.")

      with st.expander("Lihat Tabel Tren Bulanan", expanded=False):
        st.dataframe(df_tren, width="stretch", hide_index=True)
  except FileNotFoundError:
    st.info(
        "File `data/tren_ulasan_bulanan.csv` belum ada. "
        "Kalau file tren dari tim sudah tersedia, taruh di folder `data/` lalu refresh."
    )
elif halaman == "Error Analysis":
    st.subheader("Tabel Ulasan & Prediksi (Error Analysis)")
    ratings = sorted(df["rating"].dropna().unique().tolist())
    selected_ratings = st.sidebar.multiselect("Rating", ratings, default=ratings)

if "sentiment" in df.columns:
    sentiments = sorted(df["sentiment"].dropna().unique().tolist())
    selected_sentiments = st.sidebar.multiselect(
        "Sentimen Asli", sentiments, default=sentiments
    )
else:
    selected_sentiments = []
    st.sidebar.caption("Filter Sentimen Asli nonaktif (kolom `sentiment` belum ada).")

    min_conf = float(df["keyakinan"].min()) if "keyakinan" in df.columns else 0.0
    max_conf = float(df["keyakinan"].max()) if "keyakinan" in df.columns else 1.0
    conf_range = st.sidebar.slider(
        "Rentang Keyakinan",
        min_value=round(min_conf, 3),
        max_value=round(max_conf, 3),
    )
filtered = df.copy()
if "rating" in filtered.columns and "selected_ratings" in locals():
    filtered = filtered[filtered["rating"].isin(selected_ratings)]

if "sentiment" in filtered.columns and selected_sentiments:
    filtered = filtered[filtered["sentiment"].isin(selected_sentiments)]

if "keyakinan" in filtered.columns:
    if "conf_range" in locals() and conf_range is not None:
        filtered = filtered[filtered["keyakinan"].between(conf_range[0], conf_range[1])]
    else:
        conf_series = pd.to_numeric(filtered["keyakinan"], errors="coerce")
        filtered = filtered[conf_series.notna()]

only_errors_active = bool(locals().get("only_errors", False))
if only_errors_active:
    if "is_error" in filtered.columns:
        filtered = filtered[filtered["is_error"]]
    elif {"sentiment", "prediksi"}.issubset(filtered.columns):
        filtered = filtered[filtered["sentiment"] != filtered["prediksi"]]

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
with st.expander("Perbandingan Model (Multinomial Naive Bayes vs Logistic Regression)", expanded=False):
    try:
      df_models = pd.read_csv("data/model_comparison.csv")
      st.dataframe(df_models, width="stretch", hide_index=True)

      cols_metric = [c for c in ["accuracy", "f1_macro"] if c in df_models.columns]
      if "model" in df_models.columns and cols_metric:
        plot_df = df_models.set_index("model")[cols_metric].apply(pd.to_numeric, errors="coerce")
        if plot_df.notna().any().any():
          df_melt = plot_df.reset_index().melt(
              id_vars="model",
              value_vars=cols_metric,
              var_name="Metrik",
              value_name="Skor",
          )
          chart = (
              alt.Chart(df_melt)
              .mark_bar()
              .encode(
                  x=alt.X("model:N", title="Model"),
                  xOffset="Metrik:N",
                  y=alt.Y("Skor:Q", scale=alt.Scale(domain=[0, 1]), title="Skor (0 - 1)"),
                  color=alt.Color("Metrik:N", title="Metrik"),
                  tooltip=["model", "Metrik", alt.Tooltip("Skor:Q", format=".4f")],
              )
              .properties(height=300)
          )
          st.altair_chart(chart, width="stretch")
          st.caption("Skala metrik 0-1 (Accuracy & F1-Macro). Selisih keduanya menandakan pengaruh class imbalance.")
        else:
          st.info("Angka metrik MNB vs LogReg masih kosong di data/model_comparison.csv.")
      else:
        st.info("Kolom model/accuracy/f1_macro belum lengkap di data/model_comparison.csv.")
    except Exception as e:
      st.warning(f"Gagal memuat data/model_comparison.csv: {e}")


with st.expander("Top TF-IDF per Sentimen", expanded=True):
    try:
        df_tfidf = pd.read_csv("data/top_tfidf.csv")
        st.dataframe(df_tfidf, use_container_width=True, hide_index=True)
    except Exception as e:
        st.warning(f"Gagal memuat data/top_tfidf.csv: {e}")
