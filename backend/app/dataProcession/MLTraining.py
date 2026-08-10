"""Train TensorFlow intent classification model from intents.json."""

from __future__ import annotations

import json
import pickle
import re
from pathlib import Path

import numpy as np
from tensorflow import keras

IGNORE_WORDS = {"?", "!", ".", ",", ":", ";", "'", '"'}


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[A-Za-z0-9_]+", text.lower())
    return [token for token in tokens if token not in IGNORE_WORDS]


def _build_dataset(intents_payload: dict) -> tuple[np.ndarray, np.ndarray, list[str], list[str]]:
    words: list[str] = []
    classes: list[str] = []
    documents: list[tuple[list[str], str]] = []

    for intent in intents_payload.get("intents", []):
        tag = str(intent.get("tag", "")).strip()
        if not tag:
            continue
        if tag not in classes:
            classes.append(tag)

        for pattern in intent.get("patterns", []):
            tokenized = _tokenize(str(pattern))
            words.extend(tokenized)
            documents.append((tokenized, tag))

    words = sorted(set(words))
    classes = sorted(set(classes))

    training: list[list[int]] = []
    labels: list[list[int]] = []
    output_empty = [0] * len(classes)

    for tokenized, tag in documents:
        bag = [1 if word in tokenized else 0 for word in words]
        row = output_empty.copy()
        row[classes.index(tag)] = 1
        training.append(bag)
        labels.append(row)

    return np.array(training, dtype=np.float32), np.array(labels, dtype=np.float32), words, classes


def train_chatbot_model(
    intents_path: Path,
    model_path: Path,
    metadata_path: Path,
    epochs: int = 250,
    batch_size: int = 8,
) -> tuple[Path, Path]:
    intents_payload = json.loads(intents_path.read_text(encoding="utf-8"))
    x_train, y_train, words, classes = _build_dataset(intents_payload)

    if x_train.size == 0 or y_train.size == 0:
        raise ValueError("Training data is empty. Check intents.json patterns and tags.")

    model = keras.Sequential(
        [
            keras.layers.Input(shape=(x_train.shape[1],)),
            keras.layers.Dense(16, activation="relu"),
            keras.layers.Dropout(0.2),
            keras.layers.Dense(16, activation="relu"),
            keras.layers.Dense(y_train.shape[1], activation="softmax"),
        ]
    )

    model.compile(loss="categorical_crossentropy", optimizer="adam", metrics=["accuracy"])
    model.fit(x_train, y_train, epochs=epochs, batch_size=batch_size, verbose=0)

    model_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)

    model.save(model_path)
    with metadata_path.open("wb") as f:
        pickle.dump({"words": words, "classes": classes, "intents": intents_payload}, f)

    return model_path, metadata_path


def main() -> None:
    try:
        import tensorflow  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            "TensorFlow is not available in this Python environment. "
            "Use Python 3.10/3.11 and install tensorflow before training."
        ) from exc

    root = Path(__file__).resolve().parents[1]
    intents_path = root / "intents.json"
    model_path = root / "dataProcession" / "chatbot_model.keras"
    metadata_path = root / "dataProcession" / "chatbot_metadata.pkl"

    trained_model_path, trained_metadata_path = train_chatbot_model(
        intents_path=intents_path,
        model_path=model_path,
        metadata_path=metadata_path,
    )
    print(f"Model saved to: {trained_model_path}")
    print(f"Metadata saved to: {trained_metadata_path}")


if __name__ == "__main__":
    main()