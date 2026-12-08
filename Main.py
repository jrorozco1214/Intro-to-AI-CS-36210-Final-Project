import argparse
from pathlib import Path
import joblib
import numpy as np
from util.clean import clean_text
from util.read import read_document
from util.segment import split_into_paragraphs

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MODEL_PATH = BASE_DIR / "model" / "agreement_classifier.joblib"



def compute_document_risk(para_probs: np.ndarray, high_risk_cutoff: float = 0.50) -> float:
    """Length-stable document risk combining peak risk, high-risk paragraph severity, and average risk."""
    if len(para_probs) == 0:
        return 0.0
    max_prob = float(np.max(para_probs))
    mean_prob = float(np.mean(para_probs))
    elevated = para_probs[para_probs >= high_risk_cutoff]
    elevated_mean = float(np.mean(elevated)) if len(elevated) > 0 else 0.0
    return float(np.clip(0.45 * max_prob + 0.35 * elevated_mean + 0.20 * mean_prob, 0.0, 1.0))


def extract_top_malicious_phrases(
    pipeline,
    cleaned_paragraphs: list[str],
    para_probs: np.ndarray,
    top_n: int = 20,
    risk_cutoff: float = 0.50,
) -> list[tuple[str, float, float]]:
    """Return top N deduplicated malicious n-grams from risky paragraphs: (phrase, weight, share_pct)."""
    if not cleaned_paragraphs or len(para_probs) == 0:
        return []

    vectorizer = pipeline.named_steps["tfidf"]
    clf = pipeline.named_steps["clf"]

    malicious_idx = list(clf.classes_).index("malicious")
    weights = clf.coef_[0] if len(clf.classes_) == 2 else clf.coef_[malicious_idx]
    if len(clf.classes_) == 2 and clf.classes_[1] != "malicious":
        weights = -weights

    risky_mask = para_probs >= risk_cutoff
    if np.any(risky_mask):
        target_texts = [p for p, keep in zip(cleaned_paragraphs, risky_mask) if keep]
        target_weights = para_probs[risky_mask][:, None]
    else:
        target_texts = cleaned_paragraphs
        target_weights = para_probs[:, None]

    feature_names = vectorizer.get_feature_names_out()
    tfidf_matrix = vectorizer.transform(target_texts)
    weighted_tfidf = np.asarray(tfidf_matrix.multiply(target_weights).mean(axis=0)).ravel()

    positive_contrib_sum = 0.0
    raw_items: list[tuple[str, float, float]] = []

    for idx, term in enumerate(feature_names):
        w = float(weights[idx])
        tfidf_val = float(weighted_tfidf[idx])
        if w > 0.0 and tfidf_val > 0.0:
            contrib = w * tfidf_val
            raw_items.append((term, w, contrib))
            positive_contrib_sum += contrib

    raw_items.sort(key=lambda item: item[2], reverse=True)

    selected: list[tuple[str, float, float]] = []
    for term, w, contrib in raw_items:
        term_tokens = set(term.split())
        is_redundant = any(
            term != chosen_phrase and term_tokens.issubset(set(chosen_phrase.split()))
            for chosen_phrase, _, _ in selected
        )
        if is_redundant:
            continue
        share_pct = (contrib / positive_contrib_sum * 100.0) if positive_contrib_sum > 0 else 0.0
        selected.append((term, w, share_pct))
        if len(selected) >= top_n:
            break

    return selected


# def analyze_agreement(
#     input_file: str | Path,
#     model_path: str | Path = DEFAULT_MODEL_PATH,
#     output_file: str | Path = "output.txt",
#     threshold: float = 0.50,
# ) -> None:
#     pipeline = joblib.load(model_path)
#     raw_text = read_document(input_file)
#     paragraphs = split_into_paragraphs(raw_text, min_words=4)
#     if not paragraphs:
#         paragraphs = [raw_text]

#     cleaned_paragraphs = [clean_text(p) for p in paragraphs]
#     cleaned_paragraphs = [c for c in cleaned_paragraphs if c]

#     clf = pipeline.named_steps["clf"]
#     malicious_idx = list(clf.classes_).index("malicious")
#     para_probs = pipeline.predict_proba(cleaned_paragraphs)[:, malicious_idx]

#     risk_prob = compute_document_risk(para_probs)
#     label = "malicious" if risk_prob >= threshold else "non-malicious"

#     top_phrases = extract_top_malicious_phrases(
#         pipeline=pipeline,
#         cleaned_paragraphs=cleaned_paragraphs,
#         para_probs=para_probs,
#         top_n=20,
#     )

#     lines = [
#         f"Document: {Path(input_file).name}",
#         f"Label: {label}",
#         f"Risk Probability: {risk_prob:.4f} ({risk_prob * 100:.2f}%)",
#         f"Paragraphs Analyzed: {len(cleaned_paragraphs)} (Max Paragraph Risk: {np.max(para_probs) * 100:.2f}%)",
#         "",
#         "Top 20 Malicious Words/Phrases:",
#         "Rank | Phrase | Weight | Contribution %",
#         "-" * 52,
#     ]

#     for rank, (phrase, weight, pct) in enumerate(top_phrases, start=1):
#         lines.append(f"{rank:2d}    {phrase}  {weight:+.4f}  {pct:.2f}%")

#     if not top_phrases:
#         lines.append("No positive-weight malicious n-grams detected in this document.")

#     out_path = Path(output_file)
#     out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
#     print(f"Wrote analysis to {out_path}")

def analyze_agreement(
    rawText: str,
    model_path: str | Path = DEFAULT_MODEL_PATH,
    output_file: str | Path = "output.txt",
    threshold: float = 0.50,
) -> None:
    pipeline = joblib.load(model_path)
    #raw_text = read_document(input_file)
    paragraphs = split_into_paragraphs(rawText, min_words=4)
    if not paragraphs:
        paragraphs = [rawText]

    cleaned_paragraphs = [clean_text(p) for p in paragraphs]
    cleaned_paragraphs = [c for c in cleaned_paragraphs if c]

    clf = pipeline.named_steps["clf"]
    malicious_idx = list(clf.classes_).index("malicious")
    para_probs = pipeline.predict_proba(cleaned_paragraphs)[:, malicious_idx]

    risk_prob = compute_document_risk(para_probs)
    label = "malicious" if risk_prob >= threshold else "non-malicious"

    top_phrases = extract_top_malicious_phrases(
        pipeline=pipeline,
        cleaned_paragraphs=cleaned_paragraphs,
        para_probs=para_probs,
        top_n=20,
    )

    lines = [
        f"Label: {label}",
        f"Risk Probability: {risk_prob:.4f} ({risk_prob * 100:.2f}%)",
        f"Paragraphs Analyzed: {len(cleaned_paragraphs)} (Max Paragraph Risk: {np.max(para_probs) * 100:.2f}%)",
        "",
        "Top 20 Malicious Words/Phrases:",
        "Rank | Phrase | Weight | Contribution %",
        "-" * 52,
    ]

    for rank, (phrase, weight, pct) in enumerate(top_phrases, start=1):
        lines.append(f"{rank:2d}    {phrase}  {weight:+.4f}  {pct:.2f}%")

    if not top_phrases:
        lines.append("No positive-weight malicious n-grams detected in this document.")

    out_path = Path(output_file)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote analysis to {out_path}")

    return lines


def main(rawText) -> None:
    # parser = argparse.ArgumentParser(description="Classify an agreement and export top malicious phrases.")
    # parser.add_argument("input_file", help="Path to .txt, .pdf, or .docx agreement")
    # parser.add_argument(
    #     "--model",
    #     default=str(DEFAULT_MODEL_PATH),
    #     help="Path to trained joblib model (default: model/agreement_classifier.joblib next to Main.py)",
    # )
    # parser.add_argument("--output", default="output/output.txt", help="Path to output text report")
    # parser.add_argument("--threshold", type=float, default=0.60, help="Risk probability threshold for malicious")
    # args = parser.parse_args()

    resultLines = analyze_agreement(
        rawText= rawText,
        model_path=str(DEFAULT_MODEL_PATH),
        output_file=str('output.txt'),
        threshold=0.50,
    )

    return resultLines


# if __name__ == "__main__":
#     main()