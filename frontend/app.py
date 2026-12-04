import os


import folium
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from streamlit_folium import st_folium


API_URL = os.getenv("API_URL", "http://localhost:8000")
COLORS = {"critique": "#d62728", "faible": "#ff7f0e", "correct": "#2ca02c"}


st.set_page_config(page_title="Urban Mobility Intelligence", layout="wide")



def api_get(path: str, params: dict | None = None):
    try:
        r = requests.get(f"{API_URL}{path}", params=params, timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as exc:
        st.error(f"API indisponible ({path}): {exc}")
        st.stop()



def battery_color(pct: float) -> str:
    return COLORS["critique"] if pct < 20 else COLORS["faible"] if pct < 40 else COLORS["correct"]



st.title("Real-Time Urban Mobility Intelligence")


with st.sidebar:
    st.header("Filtres")
    only_critical = st.checkbox("Batterie < 20 % uniquement")
    battery_max = 20 if only_critical else st.slider("Batterie maximale (%)", 0, 100, 100)
    range_min = st.slider("Autonomie minimale (km)", 0, 100, 0)
    availability = st.selectbox("Disponibilité", ["Tous", "Disponibles", "Indisponibles"])
    vtype = st.selectbox("Type de véhicule", ["Tous", "dott_bicycle"])
    max_points = st.slider("Points max sur la carte", 100, 3000, 1000, step=100)
    period = st.selectbox("Période historique", ["24 heures", "7 jours", "30 jours"])
    if st.button("Actualiser"):
        st.rerun()


period_hours = {"24 heures": 24, "7 jours": 168, "30 jours": 720}[period]


params = {"range_min": range_min}
if battery_max < 100:
    params["battery_max"] = battery_max if only_critical else battery_max + 0.01
if availability != "Tous":
    params["available"] = availability == "Disponibles"
if vtype != "Tous":
    params["vehicle_type"] = vtype


kpis = api_get("/kpis")
last = api_get("/last-ingestion")
st.caption(f"Dernière ingestion : {last['ingested_at']} — statut {last['status']}")


c = st.columns(7)
c[0].metric("Total", kpis["total"])
c[1].metric("Disponibles", kpis["available"])
c[2].metric("Batterie moyenne", f"{kpis['avg_battery']} %")
c[3].metric("Critiques (<20 %)", kpis["critical"])
c[4].metric("Désactivés", kpis["disabled"])
c[5].metric("Réservés", kpis["reserved"])
c[6].metric("Autonomie moy.", f"{kpis['avg_range_km']} km")


data = api_get("/vehicles", params)
df = pd.DataFrame(data["items"])
st.subheader(f"{data['count']} véhicules après filtres")


if df.empty:
    st.warning("Aucun véhicule ne correspond aux filtres.")
    st.stop()


g1, g2, g3 = st.columns(3)
dist = pd.DataFrame(api_get("/stats/battery-distribution"))
g1.plotly_chart(px.bar(dist, x="level", y="count", color="level",
                       color_discrete_map=COLORS, title="Niveaux de batterie"),
                use_container_width=True)
g2.plotly_chart(px.histogram(df, x="range_km", nbins=20, title="Distribution des autonomies (km)"),
                use_container_width=True)
g3.plotly_chart(px.pie(pd.DataFrame(api_get("/stats/status")), names="status",
                       values="count", title="Répartition des statuts"),
                use_container_width=True)


st.subheader(f"Évolution de la flotte ({period})")
history = api_get("/history/fleet", {"hours": period_hours})
hist_df = pd.DataFrame(history["items"])
if not hist_df.empty:
    hist_df["snapshot_ts"] = pd.to_datetime(hist_df["snapshot_ts"])
    hist_df = hist_df.sort_values("snapshot_ts")


    h1, h2 = st.columns(2)
    h1.plotly_chart(
        px.line(hist_df, x="snapshot_ts", y="total",
                title="Total de véhicules dans le temps",
                labels={"snapshot_ts": "Horodatage", "total": "Total"}),
        use_container_width=True,
    )
    h2.plotly_chart(
        px.line(hist_df, x="snapshot_ts", y="critical",
                title="Véhicules critiques dans le temps",
                labels={"snapshot_ts": "Horodatage", "critical": "Critiques"},
                line_shape="spline"),
        use_container_width=True,
    )
else:
    st.info("Aucun historique disponible pour cette période.")


st.subheader("Carte")
m = folium.Map(location=[48.8566, 2.3522], zoom_start=12, tiles="cartodbpositron")
for _, r in df.sort_values("battery_pct").head(max_points).iterrows():
    folium.CircleMarker(
        [r["lat"], r["lon"]], radius=4, color=battery_color(r["battery_pct"]),
        fill=True, fill_opacity=0.8,
        popup=folium.Popup(
            f"<b>{r['bike_id'][:8]}</b><br>Batterie : {r['battery_pct']} %<br>"
            f"Autonomie : {r['range_km']} km<br>Disponible : {r['available']}", max_width=250),
    ).add_to(m)
st_folium(m, height=500, use_container_width=True, returned_objects=[])


st.subheader("Véhicules (batterie croissante)")
st.dataframe(df[["bike_id", "vehicle_type_id", "battery_pct", "range_km", "available",
                 "last_reported"]].head(500), use_container_width=True)