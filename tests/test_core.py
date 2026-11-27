import io

import numpy as np
import pytest
from PIL import Image

from plant_disease import inference
from plant_disease.knowledge import get_info
from plant_disease.labels import CLASS_NAMES, split_label
from plant_disease.report import result_row, text_report, to_csv


def test_every_class_has_info_and_a_readable_name():
    assert len(CLASS_NAMES) == len(set(CLASS_NAMES)) == 38
    for label in CLASS_NAMES:
        crop, condition = split_label(label)
        assert crop and condition and "_" not in crop + condition
        assert get_info(label)["management"]


def test_top_k_orders_and_filters_by_crop():
    probs = np.zeros(38)
    probs[0], probs[20], probs[21] = 0.5, 0.3, 0.2
    assert inference.top_k(probs, 1)[0][0] == CLASS_NAMES[0]
    ranked = inference.top_k(probs, 3, "Potato")
    assert [name for name, _ in ranked][:2] == CLASS_NAMES[20:22]
    assert ranked[0][1] == pytest.approx(0.6)


def test_crop_filter_never_returns_other_crops():
    assert len(inference.top_k(np.full(38, 1 / 38), 3, "Soybean")) == 1


def test_open_image_rejects_non_images():
    with pytest.raises(inference.InvalidImageError):
        inference.open_image(io.BytesIO(b"not an image"))


def test_open_image_flattens_transparency():
    buffer = io.BytesIO()
    Image.new("RGBA", (10, 10), (0, 0, 0, 0)).save(buffer, "PNG")
    assert inference.open_image(buffer).getpixel((0, 0)) == (255, 255, 255)


def test_quality_warnings():
    dark = inference.quality_warnings(Image.new("RGB", (64, 64), "black"))
    assert any("small" in w for w in dark) and any("dark" in w for w in dark)
    noise = np.random.default_rng(0).integers(0, 80, (256, 256, 3), dtype=np.uint8)
    noise[..., 1] += 120  # sharp, green
    assert inference.quality_warnings(Image.fromarray(noise)) == []


def test_reports():
    row = result_row("=cmd.png", "Apple___healthy", 0.99)
    assert row["status"] == "Healthy"
    assert result_row("a.png", "Apple___healthy", 0.3)["status"] == "Uncertain"
    assert b"'=cmd.png" in to_csv([row])
    report = text_report("a.png", [("Potato___Late_blight", 0.9), ("Potato___healthy", 0.1)])
    assert "Late blight" in report and "Management" in report


@pytest.mark.skipif(not inference.MODEL_PATH.exists(), reason="no trained model")
def test_model_predicts_and_explains():
    model = inference.load_model()
    image = Image.new("RGB", (300, 200), (60, 140, 50))
    probs = inference.predict(model, [image, image])
    assert probs.shape == (2, 38)
    assert probs.sum(axis=1) == pytest.approx(1, abs=1e-4)
    assert inference.occlusion_heatmap(model, image, 0).size == image.size
