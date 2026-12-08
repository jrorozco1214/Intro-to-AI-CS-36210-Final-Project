import argparse
from pathlib import Path
import joblib
import numpy as np
from util.clean import clean_text
from util.read import read_document
from util.segment import split_into_paragraphs

MALICIOUS_PHRASE_GROUPS: list[dict[str, object]] = [
    {
        "name": "Arbitration & Class Action Waiver",
        "triggers": [
            "waive rights class",
            "class action",
            "binding arbitration",
            "waive right",
            "arbitration",
        ],
        "explanation": (
            "The contract waives rights to legal arbitration or class action participation, "
            "which can limit your ability to pursue collective or court remedies."
        ),
    },
    {
        "name": "Personal Data Sale or Sharing",
        "triggers": [
            "sell personal information",
            "sell personal informomation",
            "share personal data",
            "third party advertisers",
            "sell data",
        ],
        "explanation": (
            "Potential risk of privacy invasion: the agreement may allow selling, licensing, "
            "or sharing your personal information with third parties."
        ),
    },
    {
        "name": "Unilateral Terms & Non-Refundable Billing",
        "triggers": [
            "non refundable",
            "any time",
            "such changes",
            "sole discretion",
            "without notice",
        ],
        "explanation": (
            "The agreement may permit unilateral changes, broad discretion, or non-refundable charges "
            "with limited advance notice."
        ),
    },
    {
        "name": "Automatic Renewal & Cancellation Traps",
        "triggers": [
            "automatically renew",
            "auto renew",
            "renewal term",
            "cancel before",
            "prior to renewal",
            "cancellation fee",
        ],
        "explanation": (
            "The contract may automatically renew into a new paid term unless you cancel within a "
            "specific window, or charge fees to cancel."
        ),
    },
    {
        "name": "Broad Liability & Indemnity Shifting",
        "triggers": [
            "indemnify and hold harmless",
            "hold harmless",
            "limitation of liability",
            "consequential damages",
            "indirect damages",
            "maximum liability",
        ],
        "explanation": (
            "You may be required to cover legal costs or damages for the other party, while their "
            "financial liability to you is capped or excluded."
        ),
    },
    {
        "name": "Unilateral Modifications & Retroactive Changes",
        "triggers": [
            "modify these terms",
            "amend this agreement",
            "update these terms",
            "revised terms",
            "continued use constitutes",
        ],
        "explanation": (
            "The provider may change terms or policies over time and treat continued use of the "
            "service as your acceptance."
        ),
    },
    {
        "name": "Content Licensing & Intellectual Property Rights",
        "triggers": [
            "royalty free",
            "perpetual license",
            "irrevocable license",
            "worldwide license",
            "sublicense",
            "assign this agreement",
        ],
        "explanation": (
            "You could be granting broad, lasting rights to use or sublicense content or submissions, "
            "or allowing the agreement to be transferred to another party without your consent."
        ),
    },
    {
        "name": "Account Suspension, Termination & Forfeiture",
        "triggers": [
            "suspend or terminate",
            "terminate your account",
            "forfeit",
            "without refund",
            "at any time without",
        ],
        "explanation": (
            "Access to your account or services could be suspended or terminated abruptly, "
            "potentially resulting in lost access or unrefunded balances."
        ),
    },
    {
        "name": "Governing Law & Distant Jurisdiction",
        "triggers": [
            "governing law",
            "exclusive jurisdiction",
            "venue shall be",
            "laws of the state",
            "courts of",
        ],
        "explanation": (
            "Disputes may be governed by a specific state or country's laws and require filing "
            "claims in a distant jurisdiction, increasing legal friction."
        ),
    }
]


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

def detect_grouped_malicious_findings(
    text: str,
    groups: list[dict[str, object]] = MALICIOUS_PHRASE_GROUPS,
) -> list[tuple[str, list[str], str]]:
    """Match cleaned text against phrase groups; return (group_name, matched_triggers, explanation)."""
    normalized = " ".join(clean_text(text).split())
    findings: list[tuple[str, list[str], str]] = []

    for group in groups:
        triggers = [clean_text(str(t)) for t in group["triggers"]]
        matched = [t for t in triggers if t and t in normalized]
        if matched:
            findings.append((str(group["name"]), matched, str(group["explanation"])))

    return findings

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

    grouped_findings = detect_grouped_malicious_findings(rawText)

    lines = [
        f"Label: {label}",
        f"Risk Probability: {risk_prob:.4f} ({risk_prob * 100:.2f}%)",
        f"Paragraphs Analyzed: {len(cleaned_paragraphs)} (Max Paragraph Risk: {np.max(para_probs) * 100:.2f}%)",
        "",
        "Top 20 Malicious Words/Phrases:",
        "Rank | Phrase | Weight | Contribution %",
        "-" * 52,
        "Grouped Malicious Clause Findings:",
    ]

    if grouped_findings:
        for group_name, matched, explanation in grouped_findings:
            lines.append(f"[{group_name}] Matched: {', '.join(matched)}")
            lines.append(f"  -> {explanation}")
            lines.append("")
    else:
        lines.append("No grouped malicious phrases detected.")

    lines.append("-" * 52)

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
        threshold=0.60,
    )

    return resultLines


# if __name__ == "__main__":
#     main()