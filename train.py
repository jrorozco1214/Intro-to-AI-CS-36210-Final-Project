from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer,ENGLISH_STOP_WORDS
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


allowed_stop_words = sorted(set(ENGLISH_STOP_WORDS) - {"no","not","nor","never","without","within","under","above","before",
                                                       "after","any","all","each","every","other","only","same","such","sole",
                                                       "waiver","waive"})

def normalize_label(val: object) -> str:
    s = str(val).strip().lower().replace("_", "-")
    if s in {"malicious", "1", "true", "yes"}:
        return "malicious"
    if s in {"non-malicious", "nonmalicious", "benign", "0", "false", "no"}:
        return "non-malicious"
    raise ValueError(f"Unrecognized label value: {val!r}")


def train_model(
    csv_path: str | Path = "labeled_paragraphs.csv",
    model_path: str | Path = "model/agreement_classifier.joblib",
    test_size: float = 0.2,
    random_state: int = 42,
) -> Pipeline:
    df = pd.read_csv(csv_path)
    required_cols = {"documentID", "paragraphID", "text", "label"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"CSV missing required columns: {sorted(missing)}")

    df = df.dropna(subset=["text", "label"]).copy()
    df["text"] = df["text"].astype(str).str.strip()
    df = df[df["text"] != ""]
    df["label"] = df["label"].map(normalize_label)

    if len(df) < 10:
        raise ValueError("Need at least 10 labeled paragraphs to train a split model.")

    unique_docs = df["documentID"].nunique()
    if unique_docs >= 5 and df["label"].nunique() == 2:
        docs = df[["documentID", "label"]].drop_duplicates("documentID")
        train_docs, test_docs = train_test_split(
            docs["documentID"],
            test_size=test_size,
            random_state=random_state,
            stratify=docs["label"] if docs["label"].value_counts().min() >= 2 else None,
        )
        train_df = df[df["documentID"].isin(train_docs)]
        test_df = df[df["documentID"].isin(test_docs)]
    else:
        stratify_target = df["label"] if df["label"].value_counts().min() >= 2 else None
        train_df, test_df = train_test_split(
            df,
            test_size=test_size,
            random_state=random_state,
            stratify=stratify_target,
        )

    pipeline = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(2, 3),
                    stop_words = allowed_stop_words,
                    min_df=2,
                    max_df=0.85,
                    sublinear_tf=True,
                    token_pattern=r"(?u)\b\[?[A-Za-z0-9_]+\]?\b",
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    C=2.0,
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=random_state,
                ),
            ),
        ]
    )

    pipeline.fit(train_df["text"], train_df["label"])

    if len(test_df) > 0:
        y_true = (test_df["label"] == "malicious").astype(int)
        y_prob = pipeline.predict_proba(test_df["text"])[:, list(pipeline.classes_).index("malicious")]
        y_pred = pipeline.predict(test_df["text"])
        print(classification_report(test_df["label"], y_pred, digits=4))
        if y_true.nunique() > 1:
            print(f"Paragraph ROC-AUC: {roc_auc_score(y_true, y_prob):.4f}")

    out_path = Path(model_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, out_path)
    print(f"Saved trained model to {out_path}")
    return pipeline


if __name__ == "__main__":
    train_model("labeled_paragraphs.csv", "model/agreement_classifier.joblib")