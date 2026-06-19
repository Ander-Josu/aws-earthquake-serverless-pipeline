from datetime import date, datetime, timezone

import pandas as pd
import plotly.express as px
import streamlit as st

from athena_client import query_to_dataframe
from config import ATHENA_TABLE, S3_CURATED_URI
from queries import TODAY_EVENTS_QUERY


st.set_page_config(
    page_title="AWS Earthquake Data Pipeline",
    page_icon=":earth_africa:",
    layout="wide",
)

st.title("AWS Earthquake Data Pipeline")
st.caption(
    "Serverless data pipeline with EventBridge, Lambda, S3, Glue, Athena, "
    "Parquet and Streamlit."
)

st.markdown(
    """
    Este dashboard visualiza terremotos recientes obtenidos desde la API publica
    de USGS. Los datos se ingieren automaticamente en AWS, se almacenan en S3,
    se catalogan con Glue/Athena y se optimizan en formato Parquet para mejorar
    el rendimiento de consulta.
    """
)

st.sidebar.header("Controles del dashboard")

selected_date = st.sidebar.date_input(
    "Fecha de ingesta",
    value=date.today(),
)

year = selected_date.strftime("%Y")
month = selected_date.strftime("%m")
day = selected_date.strftime("%d")

st.sidebar.subheader("Particion consultada")
st.sidebar.code(f"year={year}/month={month}/day={day}")

st.sidebar.subheader("Fuente analitica")
st.sidebar.write("Athena table:")
st.sidebar.code(ATHENA_TABLE)

st.sidebar.write("Storage layer:")
st.sidebar.code(S3_CURATED_URI)

if st.sidebar.button("Actualizar datos", type="primary"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.caption(
    "El boton limpia la cache de Streamlit y vuelve a consultar Athena."
)


@st.cache_data(ttl=300, show_spinner=False)
def load_events(year: str, month: str, day: str) -> pd.DataFrame:
    query = TODAY_EVENTS_QUERY.format(
        year=year,
        month=month,
        day=day,
    )
    return query_to_dataframe(query)


with st.spinner("Consultando datos optimizados en Athena..."):
    events_df = load_events(year, month, day)

last_refresh_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

if events_df.empty:
    st.warning(
        "No se encontraron datos para la fecha seleccionada. "
        "Comprueba que exista la particion correspondiente en S3 curated."
    )
    st.stop()

numeric_columns = [
    "magnitud",
    "longitud",
    "latitud",
    "profundidad_km",
    "tsunami",
]

for col in numeric_columns:
    if col in events_df.columns:
        events_df[col] = pd.to_numeric(events_df[col], errors="coerce")

if "tiempo" in events_df.columns:
    events_df["tiempo_ts"] = pd.to_datetime(
        events_df["tiempo"],
        errors="coerce",
        utc=True,
    )

# La tabla Parquet ya se crea deduplicada en Athena. Esta deduplicacion queda
# como proteccion adicional para la vista analitica.
if "id" in events_df.columns:
    events_df = events_df.drop_duplicates(subset=["id"]).copy()

significant_df = events_df[
    events_df["magnitud"] >= 4.5
].copy()

top_df = (
    events_df
    .dropna(subset=["magnitud"])
    .sort_values(by="magnitud", ascending=False)
    .head(10)
    .copy()
)

if "tiempo_ts" in events_df.columns:
    hourly_df = (
        events_df
        .dropna(subset=["tiempo_ts"])
        .assign(hora=lambda df: df["tiempo_ts"].dt.floor("h"))
        .groupby("hora", as_index=False)
        .size()
        .rename(columns={"size": "num_eventos"})
        .sort_values("hora")
    )
else:
    hourly_df = pd.DataFrame(columns=["hora", "num_eventos"])

total_events = len(events_df)
max_magnitude = events_df["magnitud"].max()
avg_depth = events_df["profundidad_km"].mean()
significant_events = len(significant_df)

st.subheader("Resumen operativo")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric("Eventos unicos", total_events)

kpi2.metric(
    "Magnitud maxima",
    round(max_magnitude, 2) if pd.notna(max_magnitude) else "N/A",
)

kpi3.metric(
    "Profundidad media",
    f"{round(avg_depth, 2)} km" if pd.notna(avg_depth) else "N/A",
)

kpi4.metric("Eventos significativos", significant_events)

st.caption(f"Ultima actualizacion del dashboard: {last_refresh_utc}")

st.divider()

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Distribucion geografica de epicentros")
    st.caption("Cada punto representa un evento sismico con coordenadas validas.")

    map_df = events_df.dropna(subset=["latitud", "longitud"]).copy()

    if map_df.empty:
        st.info("No hay coordenadas validas para mostrar el mapa.")
    else:
        map_df["map_size"] = (
            map_df["magnitud"]
            .fillna(0)
            .clip(lower=0.1)
        )

        fig_map = px.scatter_mapbox(
            map_df,
            lat="latitud",
            lon="longitud",
            size="map_size",
            color="magnitud",
            hover_name="lugar",
            hover_data={
                "magnitud": True,
                "tiempo": True,
                "profundidad_km": True,
                "tipo": True,
                "map_size": False,
                "latitud": False,
                "longitud": False,
            },
            zoom=1,
            height=520,
        )

        fig_map.update_layout(
            mapbox_style="open-street-map",
            margin={"r": 0, "t": 0, "l": 0, "b": 0},
        )

        st.plotly_chart(fig_map, use_container_width=True)

with right_col:
    st.subheader("Distribucion de magnitudes")
    st.caption("Histograma de eventos agrupados por magnitud registrada.")

    magnitude_df = events_df.dropna(subset=["magnitud"]).copy()

    if magnitude_df.empty:
        st.info("No hay magnitudes validas para mostrar el histograma.")
    else:
        fig_hist = px.histogram(
            magnitude_df,
            x="magnitud",
            nbins=25,
            title="Frecuencia de eventos por magnitud",
        )

        fig_hist.update_layout(
            xaxis_title="Magnitud",
            yaxis_title="Numero de eventos",
        )

        st.plotly_chart(fig_hist, use_container_width=True)

st.subheader("Evolucion temporal de eventos")
st.caption("Numero de terremotos detectados por hora en la particion seleccionada.")

if hourly_df.empty:
    st.info("No hay datos temporales validos para mostrar la serie temporal.")
else:
    fig_hourly = px.line(
        hourly_df,
        x="hora",
        y="num_eventos",
        markers=True,
        title="Eventos por hora",
    )

    fig_hourly.update_layout(
        xaxis_title="Hora",
        yaxis_title="Numero de eventos",
    )

    st.plotly_chart(fig_hourly, use_container_width=True)

table_col1, table_col2 = st.columns(2)

with table_col1:
    st.subheader("Top 10 por magnitud")

    top_columns = [
        "lugar",
        "magnitud",
        "tiempo",
        "profundidad_km",
        "latitud",
        "longitud",
    ]

    existing_top_columns = [col for col in top_columns if col in top_df.columns]

    st.dataframe(
        top_df[existing_top_columns],
        use_container_width=True,
        hide_index=True,
    )

with table_col2:
    st.subheader("Eventos significativos")

    if significant_df.empty:
        st.info("No hay eventos con magnitud igual o superior a 4.5.")
    else:
        significant_columns = [
            "lugar",
            "magnitud",
            "tiempo",
            "profundidad_km",
            "latitud",
            "longitud",
        ]

        existing_significant_columns = [
            col for col in significant_columns if col in significant_df.columns
        ]

        st.dataframe(
            significant_df[existing_significant_columns],
            use_container_width=True,
            hide_index=True,
        )

with st.expander("Ver datos analiticos completos"):
    st.dataframe(
        events_df,
        use_container_width=True,
        hide_index=True,
    )
