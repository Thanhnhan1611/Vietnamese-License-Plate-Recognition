"""Optional Streamlit frontend for a locally available trained model."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import streamlit as st
from PIL import Image

from alpr.pipeline import ALPRPipeline

st.set_page_config(page_title="Vietnamese ALPR", page_icon="🚘", layout="wide")
st.title("Vietnamese License Plate Recognition")
st.caption("Research prototype. Predictions are not for law-enforcement decisions.")

weights = Path("models/detection/best.pt")
method = st.selectbox(
    "Preprocessing strategy",
    ["adaptive", "original", "grayscale", "clahe", "gamma", "bilateral",
     "sharpen", "adaptive_threshold"],
)
uploaded = st.file_uploader("Upload a vehicle image", type=["jpg", "jpeg", "png"])

@st.cache_resource(show_spinner="Loading detector and OCR models...")
def load_pipeline(weights_path: str, preprocessing_method: str) -> ALPRPipeline:
    return ALPRPipeline(weights_path, preprocessing_method=preprocessing_method)

if uploaded is not None:
    rgb = np.asarray(Image.open(uploaded).convert("RGB"))
    st.image(rgb, caption="Input image", use_container_width=True)
    if st.button("Recognize plate", type="primary"):
        if not weights.is_file():
            st.error(f"Missing detector checkpoint: {weights}")
        else:
            try:
                pipeline = load_pipeline(str(weights), method)
                results = pipeline.predict(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
                if not results:
                    st.warning("No license plate was detected.")
                for index, item in enumerate(results, start=1):
                    st.subheader(f"Detection {index}")
                    st.json(item)
            except Exception as exc:  # surfaced to the UI for a local research demo
                st.error(f"Inference failed: {exc}")
else:
    st.info("A trained detector checkpoint is required at models/detection/best.pt.")
