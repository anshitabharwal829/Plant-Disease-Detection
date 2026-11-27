"""Train a MobileNetV2 transfer-learning classifier that runs well on CPU.

    python train.py --data path/to/images

The folder must hold one sub-folder per class, named as in plant_disease/labels.py.
Only the classification head is trained, on features computed once.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import tensorflow as tf

from plant_disease.inference import MODEL_PATH, file_sha256, open_image, to_array
from plant_disease.labels import CLASS_NAMES

SIZE = 160
SEED = 42


def list_images(data: Path, limit: int | None):
    rng = np.random.default_rng(SEED)
    splits = {"train": [], "val": [], "test": []}
    for index, name in enumerate(CLASS_NAMES):
        folder = data / name
        files = sorted(p for p in folder.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
        if len(files) < 10:
            raise SystemExit(f"Need at least 10 images in {folder}, found {len(files)}.")
        rng.shuffle(files)
        files = files[:limit]
        a, b = int(len(files) * 0.70), int(len(files) * 0.85)  # stratified 70/15/15
        for split, part in zip(splits, (files[:a], files[a:b], files[b:])):
            splits[split] += [(str(p), index) for p in part]
    rng.shuffle(splits["train"])
    return splits


def extract(backbone, items, flip: bool = False):
    def load(path):
        return to_array(open_image(path.numpy().decode()), (SIZE, SIZE))

    def mapper(path):
        image = tf.py_function(load, [path], tf.float32)
        image.set_shape((SIZE, SIZE, 3))
        return tf.image.flip_left_right(image) if flip else image

    paths = [p for p, _ in items]
    data = (tf.data.Dataset.from_tensor_slices(paths)
            .map(mapper, num_parallel_calls=tf.data.AUTOTUNE)
            .batch(64).prefetch(2))
    return backbone.predict(data, verbose=2), np.array([label for _, label in items])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--limit", type=int, help="max images per class (quick trial runs)")
    parser.add_argument("--output", type=Path, default=MODEL_PATH)
    parser.add_argument("--force", action="store_true", help="overwrite an existing model")
    args = parser.parse_args()
    if args.output.exists() and not args.force:
        raise SystemExit(f"{args.output} already exists. Use --force or --output.")

    tf.keras.utils.set_random_seed(SEED)
    splits = list_images(args.data, args.limit)
    print({k: len(v) for k, v in splits.items()}, flush=True)

    base = tf.keras.applications.MobileNetV2(
        input_shape=(SIZE, SIZE, 3), include_top=False, weights="imagenet", pooling="avg")
    base.trainable = False
    inputs = tf.keras.Input((SIZE, SIZE, 3))
    scaled = tf.keras.layers.Rescaling(1 / 127.5, offset=-1)(inputs)  # so callers pass 0-255
    backbone = tf.keras.Model(inputs, base(scaled, training=False))

    x_train, y_train = extract(backbone, splits["train"])
    x_flip, _ = extract(backbone, splits["train"], flip=True)
    x_train, y_train = np.concatenate([x_train, x_flip]), np.concatenate([y_train, y_train])
    x_val, y_val = extract(backbone, splits["val"])
    x_test, y_test = extract(backbone, splits["test"])

    head = tf.keras.Sequential([
        tf.keras.Input((x_train.shape[1],)),
        tf.keras.layers.Dense(256, activation="relu"),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(len(CLASS_NAMES), activation="softmax"),
    ])
    head.compile(optimizer=tf.keras.optimizers.Adam(1e-3),
                 loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    head.fit(x_train, y_train, validation_data=(x_val, y_val), epochs=40, batch_size=128, verbose=2,
             callbacks=[
                 tf.keras.callbacks.ReduceLROnPlateau(patience=2, factor=0.4),
                 tf.keras.callbacks.EarlyStopping(patience=6, restore_best_weights=True),
             ])

    predicted = head.predict(x_test, verbose=0).argmax(axis=1)
    per_class = {}
    for index, name in enumerate(CLASS_NAMES):
        hits = np.sum((predicted == index) & (y_test == index))
        total = np.sum(predicted == index) + np.sum(y_test == index)
        per_class[name] = float(2 * hits / total) if total else 0.0

    model = tf.keras.Model(inputs, head(backbone.output))
    model.save(args.output)
    info = {
        "architecture": f"MobileNetV2 (ImageNet) features with a trained head, {SIZE}x{SIZE} input",
        "dataset": f"{sum(len(v) for v in splits.values()):,} images, random 70/15/15 split. "
                   "Photos of the same leaf can fall in different splits, and field photos will "
                   "likely score lower than this.",
        "test_images": len(y_test),
        "test_accuracy": float(np.mean(predicted == y_test)),
        "test_macro_f1": float(np.mean(list(per_class.values()))),
        "per_class_f1": per_class,
        "sha256": file_sha256(args.output),
    }
    args.output.with_suffix(".json").write_text(json.dumps(info, indent=2))
    print(f"Saved {args.output}  test accuracy {info['test_accuracy']:.4f}  "
          f"macro F1 {info['test_macro_f1']:.4f}")


if __name__ == "__main__":
    main()
