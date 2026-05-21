"""
Streamlit UI: soil/climate inputs and crop recommendation for **India**.
GPS is entered by the user; the UI shows the nearest named reference area.
Run from project root: python -m streamlit run app/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent
# Streamlit puts APP_DIR on sys.path first, so `import app` would load app.py and break `from app.i18n`.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from i18n import LANG_OPTIONS, catalog_row_label, crop_display, t
from src.catalog_score import rank_catalog
from src.geo_regions import india_bounds_ok, nearest_reference
from src.indian_crop_catalog import category_label
from src.prediction import load_bundle, predict_row
from src.utils import feature_columns, model_path


def _parse_coord(text: str) -> float | None:
    s = (text or "").strip().replace(",", ".")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


st.set_page_config(
    page_title="Smart Crop Advisory",
    page_icon="🌾",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .crop-hero { font-size: 2.35rem; font-weight: 700; color: #1b5e20; line-height: 1.15; margin: 0.2rem 0 0.6rem 0; }
    .rec-label { color: #5f6368; font-size: 0.95rem; margin-bottom: 0.15rem; }
    html, body, [class*="st"] { font-family: "Noto Sans", "Noto Sans Devanagari", "Noto Sans Telugu",
      "Noto Sans Tamil", "Noto Sans Kannada", "Noto Sans Malayalam", "Noto Naskh Arabic",
      "Nirmala UI", "Mangal", "Kartika", "Gautami", "Segoe UI", system-ui, sans-serif; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def _bundle():
    return load_bundle()


def main():
    code_by_label = {label: code for code, label in LANG_OPTIONS}
    if "ui_lang" not in st.session_state:
        st.session_state.ui_lang = "en"
    lang_labels = [lbl for _, lbl in LANG_OPTIONS]
    lang_codes = [c for c, _ in LANG_OPTIONS]
    default_i = lang_codes.index(st.session_state.ui_lang) if st.session_state.ui_lang in lang_codes else 0

    lang_prev = st.session_state.get("ui_lang", "en")
    with st.sidebar:
        pick = st.selectbox(
            t(lang_prev, "lang_label"),
            options=lang_labels,
            index=default_i,
            key="ui_lang_picker",
        )
        lang = code_by_label[pick]
        st.session_state.ui_lang = lang

        st.divider()
        st.caption(t(lang, "loc_caption"))
        lat_s = st.text_input(
            t(lang, "latitude"),
            value="",
            placeholder=t(lang, "lat_placeholder"),
            key="gps_lat_input",
            help=t(lang, "lat_lon_help"),
        )
        lon_s = st.text_input(
            t(lang, "longitude"),
            value="",
            placeholder=t(lang, "lon_placeholder"),
            key="gps_lon_input",
            help=t(lang, "lat_lon_help"),
        )

        st.divider()
        st.caption(t(lang, "field_caption"))
        lat = _parse_coord(lat_s)
        lon = _parse_coord(lon_s)
        feats: dict = {}
        if lat is not None and lon is not None:
            feats["latitude"] = float(lat)
            feats["longitude"] = float(lon)
            if not india_bounds_ok(lat, lon):
                st.warning(t(lang, "warn_bounds"))
        feats["N"] = st.slider(t(lang, "n"), 0, 140, 80, help=t(lang, "n_help"))
        feats["P"] = st.slider(t(lang, "p"), 0, 145, 50)
        feats["K"] = st.slider(t(lang, "k"), 0, 205, 45)
        feats["temperature"] = st.slider(t(lang, "temp"), 5.0, 45.0, 25.0, 0.1)
        feats["humidity"] = st.slider(t(lang, "humidity"), 10.0, 100.0, 70.0, 0.1)
        feats["ph"] = st.slider(t(lang, "ph"), 4.0, 9.0, 6.5, 0.1)
        feats["rainfall"] = st.slider(t(lang, "rain"), 0.0, 320.0, 100.0, 0.1)

    st.title(t(lang, "title"))
    st.caption(t(lang, "subtitle"))
    st.info(t(lang, "scope_banner"))

    lat = _parse_coord(lat_s)
    lon = _parse_coord(lon_s)
    if lat is None or lon is None:
        st.warning(t(lang, "gps_required"))
        st.stop()
    if not (6.0 <= lat <= 38.0 and 67.0 <= lon <= 98.5):
        st.error(t(lang, "gps_invalid"))
        st.stop()
    feats["latitude"] = float(lat)
    feats["longitude"] = float(lon)

    if not model_path().exists():
        st.error(t(lang, "err_no_model").format(path=model_path()))
        st.stop()

    try:
        bundle = _bundle()
    except Exception as e:
        st.error(t(lang, "err_load").format(err=e))
        st.stop()

    names = bundle.get("feature_names") or feature_columns()
    if "latitude" not in names or "longitude" not in names:
        st.error(t(lang, "err_no_geo"))
        st.stop()

    ordered = {k: feats[k] for k in names}
    label, proba = predict_row(ordered, bundle=bundle)

    near_name, _near_km = nearest_reference(feats["latitude"], feats["longitude"])
    classes = bundle["label_encoder"].classes_
    top_n = min(5, len(classes))
    idx = proba.argsort()[::-1][:top_n]

    st.markdown(f'<p class="rec-label">{t(lang, "rec_heading")}</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="crop-hero">{crop_display(lang, label)}</p>', unsafe_allow_html=True)
    conf = float(proba.max())
    st.progress(min(conf, 1.0), text=t(lang, "confidence").format(pct=f"{conf:.0%}"))
    st.caption(t(lang, "hero_ml_note"))
    st.caption(t(lang, "area_display").format(name=near_name))

    st.subheader(t(lang, "next_best"))
    col_crop, col_prob = t(lang, "col_crop"), t(lang, "col_prob")
    chart_df = pd.DataFrame(
        {
            col_crop: [crop_display(lang, classes[i]) for i in idx],
            col_prob: [float(proba[i]) for i in idx],
        }
    )
    st.bar_chart(chart_df.set_index(col_crop), use_container_width=True)

    ranked = rank_catalog(feats, classes=classes, proba=proba, top_n=18)
    st.divider()
    st.subheader(t(lang, "catalog_heading"))
    st.caption(t(lang, "catalog_caption"))
    cat_col = t(lang, "col_category")
    fit_c = t(lang, "col_fit")
    catalog_df = pd.DataFrame(
        {
            col_crop: [catalog_row_label(lang, row[3]) for row in ranked],
            cat_col: [category_label(lang, row[2]) for row in ranked],
            fit_c: [round(row[1] * 100.0, 1) for row in ranked],
        }
    )
    st.bar_chart(catalog_df.set_index(col_crop)[fit_c], use_container_width=True)
    st.dataframe(catalog_df, use_container_width=True, hide_index=True)

    with st.expander(t(lang, "map_exp"), expanded=False):
        map_df = pd.DataFrame({"lat": [feats["latitude"]], "lon": [feats["longitude"]]})
        st.map(map_df, zoom=6, use_container_width=True)

    with st.expander(t(lang, "all_probs")):
        full = pd.DataFrame(
            {
                col_crop: [crop_display(lang, c) for c in classes],
                t(lang, "col_p"): proba.astype(float),
            }
        ).sort_values(t(lang, "col_p"), ascending=False)
        st.dataframe(full, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
