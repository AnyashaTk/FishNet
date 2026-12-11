"""Run from the repository root: uv run streamlit run app/streamlit_app.py."""

import math
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from fishnet.predict import load_model, predict
from fishnet.preprocessing import TARGET, prepare_points

st.set_page_config(page_title="FishNet", page_icon="🐟", layout="wide")
st.title("FishNet · траектории судов")
st.caption(
    "Учебная модель. Рыболовная активность ≠ доказанное нарушение. Координаты в исходных единицах."
)


@st.cache_resource
def get_model(path, modified):
    return load_model(path)


path = Path("artifacts/model.joblib")
if not path.exists():
    st.warning("Сначала обучите модель: uv run python -m fishnet.train")
    st.stop()
try:
    bundle = get_model(str(path), path.stat().st_mtime_ns)
    uploaded = st.file_uploader("CSV с траекториями", type=["csv"])
    if uploaded is None and not Path("data/sample_little.csv").exists():
        st.info("Загрузите CSV или положите data/sample_little.csv в папку data.")
        st.stop()
    raw = pd.read_csv(uploaded if uploaded is not None else "data/sample_little.csv")
    points = prepare_points(raw)
except (ValueError, OSError, KeyError) as exc:
    st.error(str(exc))
    st.stop()

keys = points[["ship", "record"]].drop_duplicates().itertuples(index=False, name=None)
keys = list(keys)
ship, record = st.selectbox(
    "Траектория", keys, format_func=lambda key: f"Судно {key[0]} · запись {key[1]}"
)
subset = points[(points.ship == ship) & (points.record == record)]
threshold = st.slider("Порог классификации", 0.0, 1.0, float(bundle["threshold"]), 0.05)
result = predict(subset, bundle, threshold).iloc[0]
a, b, c = st.columns(3)
a.metric("Точки", len(subset))
b.metric("Score модели", f"{result.score:.3f}")
c.metric("Класс", int(result.prediction))
if TARGET in subset:
    st.caption(f"Исходная разметка группы: {int(subset[TARGET].iloc[0])}")
if result.prediction:
    st.warning("Обнаружены признаки рыболовной активности")
else:
    st.info("При выбранном пороге активность не обнаружена")
# Keep feature extraction on the complete group; thin only the chart for very long trajectories.
stride = max(1, math.ceil(len(subset) / 4000))
chart_data = subset.assign(point_order=range(len(subset))).iloc[::stride].copy()
if chart_data.index[-1] != subset.index[-1]:
    chart_data = pd.concat([chart_data, subset.assign(point_order=range(len(subset))).tail(1)])
if stride > 1:
    st.caption(f"График прорежен: {len(chart_data)} точек. Модель использует все {len(subset)}.")
line = (
    alt.Chart(chart_data)
    .mark_line(point=True)
    .encode(
        x=alt.X("longitude:Q", title="longitude (исходные единицы)", scale=alt.Scale(zero=False)),
        y=alt.Y("latitude:Q", title="latitude (исходные единицы)", scale=alt.Scale(zero=False)),
        order="point_order:Q",
        tooltip=["time:N", "velocity:Q", "course:Q"],
    )
    .properties(height=380)
)
st.altair_chart(line, use_container_width=True)
if st.button("Рассчитать все траектории"):
    predictions = predict(raw, bundle, threshold)
    st.dataframe(predictions, use_container_width=True)
    st.download_button(
        "Скачать предсказания", predictions.to_csv(index=False), "predictions.csv", "text/csv"
    )
