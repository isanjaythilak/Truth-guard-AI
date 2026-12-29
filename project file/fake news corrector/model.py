import argparse
import pickle
import re
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "news_dataset.csv"
MODEL_PATH = BASE_DIR / "news_model.pkl"

SUSPICIOUS_TERMS = (
    "shocking",
    "unbelievable",
    "secret",
    "exposed",
    "must see",
    "you won't believe",
    "miracle",
    "breaking",
    "guaranteed",
    "hoax",
    "conspiracy",
    "cure",
    "share this",
    "viral",
    "urgent",
)


class FakeNewsModel:
    def __init__(self):
        self.model = self._load_model()

    def _load_model(self):
        if not MODEL_PATH.exists():
            return None

        try:
            with MODEL_PATH.open("rb") as model_file:
                return pickle.load(model_file)
        except (OSError, pickle.PickleError, EOFError, AttributeError):
            return None

    def predict(self, text):
        suspicious_terms = self.find_suspicious_terms(text)

        if self.model is not None:
            probabilities = self.model.predict_proba([text])[0]
            classes = list(self.model.classes_)

            real_index = classes.index("real") if "real" in classes else 1
            real_confidence = float(probabilities[real_index])
            is_real = real_confidence >= 0.50
            confidence = real_confidence if is_real else 1 - real_confidence
        else:
            words = re.findall(r"[a-zA-Z]+", text.lower())
            exclamation_count = text.count("!")
            score = 0.58
            score -= min(len(suspicious_terms) * 0.09, 0.36)
            score -= min(exclamation_count * 0.03, 0.12)
            if len(words) > 50:
                score += 0.04
            if len(set(words)) / max(len(words), 1) > 0.72:
                score += 0.02

            real_confidence = max(0.05, min(0.95, score))
            is_real = real_confidence >= 0.50
            confidence = real_confidence

        if suspicious_terms:
            if is_real:
                explanation = (
                    "The model leans toward real, but the text contains attention-grabbing "
                    "or emotionally loaded language."
                )
            else:
                explanation = (
                    "The model found patterns associated with unreliable reporting, "
                    "and the text contains attention-grabbing or misleading language."
                )
        elif is_real:
            explanation = (
                "The model found language patterns more commonly associated with the "
                "real-news examples in the training dataset."
            )
        else:
            explanation = (
                "The model found language patterns more commonly associated with the "
                "fake-news examples in the training dataset."
            )

        return {
            "label": "Likely Real" if is_real else "Potentially Fake",
            "confidence": round(confidence * 100, 1),
            "explanation": explanation,
            "suspicious_terms": suspicious_terms,
        }

    @staticmethod
    def find_suspicious_terms(text):
        lower_text = text.lower()
        found = []
        for term in SUSPICIOUS_TERMS:
            if term in lower_text and term not in found:
                found.append(term)

        if re.search(r"\b(?:100%|guaranteed|proof|truth)\b", lower_text):
            found.append("absolute certainty claim")
        if re.search(r"[!]{2,}|\b(?:amazing|shocking|incredible)\b", lower_text):
            found.append("emotional sensationalism")
        if re.search(r"\b(?:they don'?t want you to know|mainstream media)\b", lower_text):
            found.append("conspiracy framing")

        return list(dict.fromkeys(found))


def train_model(dataset_path=DATASET_PATH, model_path=MODEL_PATH):
    dataset = pd.read_csv(dataset_path)
    required_columns = {"text", "label"}
    if not required_columns.issubset(dataset.columns):
        raise ValueError("Dataset must contain 'text' and 'label' columns.")

    dataset = dataset.dropna(subset=["text", "label"])
    labels = dataset["label"].astype(str).str.strip().str.lower()
    if set(labels.unique()) != {"fake", "real"}:
        raise ValueError("Labels must be exactly 'real' and 'fake'.")

    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2))),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )
    pipeline.fit(dataset["text"].astype(str), labels)

    with model_path.open("wb") as model_file:
        pickle.dump(pipeline, model_file)

    print(f"Model trained successfully and saved to {model_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the fake news detection model.")
    parser.add_argument("--train", action="store_true", help="Train the model from the sample dataset.")
    args = parser.parse_args()

    if args.train:
        train_model()
    else:
        print("Use 'python model.py --train' to train the model.")
