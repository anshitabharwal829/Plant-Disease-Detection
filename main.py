"""Streamlit app: streamlit run main.py"""

import base64

import pandas as pd
import streamlit as st

from plant_disease import inference
from plant_disease.knowledge import get_info
from plant_disease.labels import CLASS_NAMES, is_healthy, split_label
from plant_disease.report import result_row, text_report, to_csv

IMAGE_TYPES = ["jpg", "jpeg", "png", "webp", "bmp"]
BANNER = inference.ROOT / "Diseases.png"
# Display name -> raw prefix used in class names
CROPS = {split_label(name)[0]: name.split("___")[0] for name in CLASS_NAMES}

st.set_page_config(page_title="Plant Disease Detection", page_icon="🌱", layout="centered")


@st.cache_resource(show_spinner="Loading model…")
def get_model(path: str, modified: float):
    """Cached; reloads automatically when the model file changes."""
    return inference.load_model(inference.Path(path))


def require_model():
    path = inference.MODEL_PATH
    if not path.exists():
        st.error(f"No model found at `{path.name}`.")
        st.markdown("Add your trained model there, or train one with `python train.py --data <folder>`.")
        st.stop()
    try:
        return get_model(str(path), path.stat().st_mtime)
    except Exception as exc:  # corrupt or incompatible model file
        st.error(f"Could not load the model: {exc}")
        st.stop()


def history() -> list[dict]:
    return st.session_state.setdefault("history", [])


def show_info(label: str):
    info = get_info(label)
    st.markdown(f"**Cause:** {info['cause']}")
    st.markdown(f"**Symptoms:** {info['symptoms']}")
    st.markdown("**What to do:**\n" + "\n".join(f"- {step}" for step in info["management"]))


def crop_selector() -> str | None:
    choice = st.selectbox("Crop (optional, narrows the answer if you know it)",
                          ["Detect automatically", *sorted(CROPS)])
    return CROPS.get(choice)


def diagnose_page():
    st.header("🔍 Diagnose a leaf")
    model = require_model()
    crop = crop_selector()
    source = st.radio("Image source", ["Upload", "Camera"], horizontal=True)
    if source == "Upload":
        upload = st.file_uploader("📷 Choose a photo of a single leaf", type=IMAGE_TYPES)
    else:
        upload = st.camera_input("Take a photo of a single leaf")
    if upload is None:
        st.info("Best results: one leaf, in focus, evenly lit, on a plain background.")
        return

    try:
        image = inference.open_image(upload)
    except inference.InvalidImageError as exc:
        st.error(str(exc))
        return
    st.image(image, caption=upload.name, width=350)
    for warning in inference.quality_warnings(image):
        st.warning(warning)

    key = (upload.file_id, crop)
    if st.button("Analyse", type="primary"):
        with st.spinner("Analysing…"):
            ranked = inference.top_k(inference.predict(model, [image])[0], 3, crop)
        st.session_state.result = (key, ranked)
        history().append(result_row(upload.name, *ranked[0]))

    # Kept in session state so the result survives reruns (heatmap, download).
    saved = st.session_state.get("result")
    if not saved or saved[0] != key:
        return
    ranked = saved[1]
    label, confidence = ranked[0]
    crop_name, condition = split_label(label)

    st.divider()
    message = f"**{crop_name}: {condition}** ({confidence:.1%} confidence)"
    if confidence < inference.LOW_CONFIDENCE:
        st.warning(f"Not sure. Best guess is {message}. Try a clearer photo or ask an expert.")
    elif is_healthy(label):
        st.success(f"✅ {message}")
    else:
        st.error(f"⚠️ {message}")

    st.subheader("Top candidates")
    for name, probability in ranked:
        st.progress(min(probability, 1.0), text=f"{' · '.join(split_label(name))}: {probability:.1%}")

    st.subheader("About this result")
    show_info(label)

    if st.checkbox("Show which parts of the leaf drove the prediction"):
        with st.spinner("Building heatmap…"):
            overlay = inference.occlusion_heatmap(model, image, CLASS_NAMES.index(label))
        st.image(overlay, caption="Redder = hiding this area lowered confidence more", width=350)

    st.download_button("⬇️ Download report", text_report(upload.name, ranked),
                       file_name="plant_report.txt", mime="text/plain")


def batch_page():
    st.header("🗂️ Batch analysis")
    model = require_model()
    crop = crop_selector()
    uploads = st.file_uploader("Choose several leaf photos", type=IMAGE_TYPES, accept_multiple_files=True)
    if not uploads:
        return
    key = (tuple(u.file_id for u in uploads), crop)
    if st.button(f"Analyse {len(uploads)} image(s)", type="primary"):
        rows, failed = [], []
        progress = st.progress(0.0)
        for start in range(0, len(uploads), 16):  # small chunks keep memory flat
            names, images = [], []
            for upload in uploads[start:start + 16]:
                try:
                    images.append(inference.open_image(upload))
                    names.append(upload.name)
                except inference.InvalidImageError:
                    failed.append(upload.name)
            if images:
                for name, probs in zip(names, inference.predict(model, images)):
                    rows.append(result_row(name, *inference.top_k(probs, 1, crop)[0]))
            progress.progress(min(1.0, (start + 16) / len(uploads)))
        progress.empty()
        st.session_state.batch = (key, rows, failed)
        history().extend(rows)

    saved = st.session_state.get("batch")
    if not saved or saved[0] != key:
        return
    _, rows, failed = saved
    if failed:
        st.warning("Could not read: " + ", ".join(failed))
    if rows:
        counts = pd.Series([r["status"] for r in rows]).value_counts()
        for column, status in zip(st.columns(3), ["Healthy", "Diseased", "Uncertain"]):
            column.metric(status, int(counts.get(status, 0)))
        st.dataframe(pd.DataFrame(rows), hide_index=True)
        st.download_button("⬇️ Download CSV", to_csv(rows), file_name="batch_results.csv", mime="text/csv")


def history_page():
    st.header("🕘 History")
    rows = history()
    if not rows:
        st.info("No analyses yet. History is kept for this browser session only.")
        return
    frame = pd.DataFrame(rows)
    st.dataframe(frame, hide_index=True)
    st.subheader("Conditions seen")
    st.bar_chart((frame["crop"] + ": " + frame["condition"]).value_counts(), horizontal=True)
    left, right = st.columns(2)
    left.download_button("⬇️ Download CSV", to_csv(rows), file_name="history.csv", mime="text/csv")
    if right.button("🗑️ Clear history"):
        st.session_state.history = []
        st.rerun()


def library_page():
    st.header("📚 Disease library")
    crop = st.selectbox("Crop", sorted(CROPS))
    search = st.text_input("Search names and symptoms").strip().lower()
    matches = 0
    for label in CLASS_NAMES:
        name, condition = split_label(label)
        if name != crop or is_healthy(label):
            continue
        info = get_info(label)
        if search and search not in f"{condition} {info['symptoms']} {info['cause']}".lower():
            continue
        matches += 1
        with st.expander(condition):
            show_info(label)
    if not matches:
        st.info("No matching diseases. Some crops are only covered as healthy leaves.")


def about_page():
    st.header("ℹ️ About the model")
    st.markdown(
        f"Recognises **{len(CLASS_NAMES)} classes** across **{len(CROPS)} crops**: "
        f"{', '.join(sorted(CROPS))}."
    )
    st.warning(
        "The model always picks one of these classes, even for other plants or non-leaf photos. "
        "Treat results as screening, not a diagnosis."
    )
    info = inference.load_model_info()
    if info:
        left, middle, right = st.columns(3)
        left.metric("Test accuracy", f"{info['test_accuracy']:.1%}")
        middle.metric("Macro F1", f"{info['test_macro_f1']:.3f}")
        right.metric("Test images", f"{info['test_images']:,}")
        st.caption(f"{info['architecture']}. {info['dataset']}")
        worst = sorted(info["per_class_f1"].items(), key=lambda item: item[1])[:5]
        st.subheader("Weakest classes")
        st.dataframe(pd.DataFrame(
            [{"class": " · ".join(split_label(k)), "F1": round(v, 3)} for k, v in worst]), hide_index=True)
    else:
        st.info("No evaluation metrics are recorded for the current model file.")


PAGES = {
    "Diagnose": diagnose_page,
    "Batch analysis": batch_page,
    "History": history_page,
    "Disease library": library_page,
    "About the model": about_page,
}

st.sidebar.title("🌱 Plant Disease Detection")
st.sidebar.caption("For sustainable agriculture")
page = st.sidebar.radio("Page", list(PAGES))

if BANNER.exists():
    encoded = base64.b64encode(BANNER.read_bytes()).decode()
    st.markdown(f'<img src="data:image/png;base64,{encoded}" alt="Leaf diseases" style="width:100%">',
                unsafe_allow_html=True)
PAGES[page]()
