"""Class names in the order the model outputs them."""

CLASS_NAMES = [
    "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
    "Blueberry___healthy", "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy", "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_", "Corn_(maize)___Northern_Leaf_Blight", "Corn_(maize)___healthy",
    "Grape___Black_rot", "Grape___Esca_(Black_Measles)", "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy", "Orange___Haunglongbing_(Citrus_greening)", "Peach___Bacterial_spot",
    "Peach___healthy", "Pepper,_bell___Bacterial_spot", "Pepper,_bell___healthy",
    "Potato___Early_blight", "Potato___Late_blight", "Potato___healthy",
    "Raspberry___healthy", "Soybean___healthy", "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch", "Strawberry___healthy", "Tomato___Bacterial_spot",
    "Tomato___Early_blight", "Tomato___Late_blight", "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot", "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot", "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

_DISPLAY_OVERRIDES = {
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": "Gray leaf spot (Cercospora)",
    "Orange___Haunglongbing_(Citrus_greening)": "Huanglongbing (citrus greening)",
    "Tomato___Spider_mites Two-spotted_spider_mite": "Two-spotted spider mite",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "Yellow leaf curl virus",
    "Tomato___Tomato_mosaic_virus": "Mosaic virus",
}


def split_label(label: str) -> tuple[str, str]:
    """Turn 'Apple___Black_rot' into ('Apple', 'Black rot')."""
    crop, condition = label.split("___", 1)
    crop = crop.replace("_(including_sour)", "").replace("_(maize)", "")
    crop = {"Pepper,_bell": "Bell pepper"}.get(crop, crop)
    condition = _DISPLAY_OVERRIDES.get(label, condition.replace("_", " ").strip())
    return crop, condition[0].upper() + condition[1:]


def is_healthy(label: str) -> bool:
    return label.endswith("___healthy")
