# 🌱 Plant Disease Detection System for Sustainable Agriculture

A Streamlit web app that detects plant diseases from leaf photos using TensorFlow/Keras.
It recognises 38 classes (diseased and healthy) across 14 crops.

## Features

- Upload a photo or use the camera
- Top 3 predictions with confidence, and a warning when the model is unsure
- Optional crop selection to narrow the result
- Photo quality warnings (small, dark, washed out, blurry, not leaf-like)
- Cause, symptoms and management advice for each condition
- Heatmap showing which parts of the leaf drove the prediction
- Batch analysis with CSV export
- Session history with chart and export
- Downloadable text report
- Searchable disease library and a model metrics page

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run main.py
```

## Model

The model file is not stored in git. Either put your own `trained_plant_disease_model.keras`
in the project root (38 outputs in the order of `plant_disease/labels.py`, input pixels 0-255),
or train one from a folder with one sub-folder of images per class, for example `raw/color` from
[PlantVillage-Dataset](https://github.com/spMohanty/PlantVillage-Dataset)
(check its terms of use before redistributing images or a model):

```bash
python train.py --data path/to/raw/color --limit 400
```

`train.py` uses MobileNetV2 transfer learning and runs on a CPU. It writes the model and a
metrics file next to it. With `--limit 400` it reached 95.6% accuracy and 0.956 macro F1 on a
random held-out split. That figure is optimistic for real use: photos of the same leaf can land
in different splits, and the images are taken on plain backgrounds.

Set `PLANT_MODEL_PATH` to load a model from another location.

The notebooks are the original, larger CNN experiments and expect a `Dataset1/` folder.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Limitations

The model always answers with one of its 38 classes, even for unsupported plants or non-leaf
photos. Treat results as screening and confirm with a local agronomist before treating a crop.
