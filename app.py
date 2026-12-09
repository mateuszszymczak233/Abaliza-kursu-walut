import pandas as pd
import streamlit as st
import altair as alt

st.set_page_config(page_title = "Kurs waluty", layout="wide")
st.markdown("""
<style>
#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 1.5rem;}
[data-testid="stMetric"] {
    background: #F3F3F3;
    border: 1px solid #DDD;
    border-radius: 12px;
    padding: 16px;
}
</style>
""", unsafe_allow_html=True)
@st.cache_data
def wczytaj_dane():
    df= pd.read_csv("miesiecznie-2026-12-01.csv")
    df["Rok"] = pd.to_datetime(df["miesiac"], format="%Y-%m", errors="coerce").dt.year
    return df[df["tabela"] == "podstawowa"].copy()
df = wczytaj_dane()
st.title("Kurs waluty")
kol_waluta, kol_szukaj = st.columns([3, 1])
with kol_waluta:
    waluta = st.radio(
        "Waluta",
        sorted(df["waluta"].unique()),
        horizontal=True,
        label_visibility="collapsed",
    )
with kol_szukaj:
    szukaj = st.text_input("Szukaj Banku", placeholder="Szukaj Banku...", label_visibility="collapsed")
dane = df[df["waluta"] == waluta]
if szukaj:
    dane = dane[dane["bank"].str.contains(szukaj, case=False, na=False)]
if dane.empty:
    st.warning("Brak danych")
    st.stop()
roczne = dane.groupby("Rok").agg(
    kupno = ("kupno_srednio", "mean"),
    sprzedaz = ("sprzedaz_srednio", "mean"),
    spread=("spread_mediana_proc", "mean"),
)
ostatni = roczne.iloc[-1]
poprzedni = roczne.iloc[-2] if len(roczne) >1 else None
rok = int(roczne.index[-1])
k1, k2, k3 = st.columns(3)
k1.metric(
    f"Średni kurs kupna ({rok})", f"{ostatni['kupno']:.3f} zł",
    f"{(ostatni['kupno'] / poprzedni['kupno'] - 1) * 100:+.1f}% r/r"
    if poprzedni is not None else None,
)
k2.metric(
    f"Średni kurs sprzedaży ({rok})", f"{ostatni['sprzedaz']:.3f} zł",
    f"{(ostatni['sprzedaz'] / poprzedni['sprzedaz'] - 1) * 100:+.1f}% r/r"
    if poprzedni is not None else None,
)
k3.metric(
    f"Średni spread ({rok})", f"{ostatni['spread']:.2f}%",
    f"{ostatni['spread'] - poprzedni['spread']:+.2f} p.p. r/r"
    if poprzedni is not None else None,
    delta_color="inverse",
)

wykres = roczne[["kupno", "sprzedaz"]].copy()
wykres.index = roczne.index.astype(int)
wykres = (
    wykres.rename_axis("Rok")
    .reset_index()
    .melt(id_vars="Rok", var_name="Rodzaj kursu", value_name="Kurs")
)
fig = alt.Chart(wykres).mark_line(point=True).encode(
    x=alt.X("Rok:O", axis=alt.Axis(format="d", title="Rok")),
    y=alt.Y("Kurs:Q", title="Kurs"),
    color=alt.Color("Rodzaj kursu:N", title=""),
    tooltip=["Rok:O", "Rodzaj kursu:N", alt.Tooltip("Kurs:Q", format=".3f")]
).properties(height=400)
st.subheader("Średni kurs w kolejnych latach")
st.altair_chart(fig, use_container_width=True)
lewa, prawa = st.columns(2)
with lewa:
    st.subheader("Banki według średniego spreadu")
    ranking = (
        dane.groupby("bank")["spread_mediana_proc"].mean().round(2).sort_values().reset_index().rename(columns={"bank": "Bank",
                                                                                                                "spread_mediana_proc": "Średni spread (%)"})
    )
    st.dataframe(ranking, hide_index=True, use_container_width=True)
with prawa:
    st.subheader("Średni spread według roku")
    st.bar_chart(roczne["spread"])