import joblib
import numpy as np
import util.read as read
import util.clean as clean

tfidf = joblib.load("models/tfidf.joblib")
clf = joblib.load("models/clf.joblib")

chunks = read.read_chunks(r"data\test\test1.txt", chunk_size=500)
cleaned_chunks = [clean.clean_text(c) for c in chunks]

chunk_scores = tfidf.transform(cleaned_chunks).toarray()
probabilities = clf.predict_p(chunk_scores)

max_prob = float(np.max(probabilities))
prediction = 1 if max_prob >= 0.5 else 0

label = "MALICIOUS" if prediction == 1 else "NON-MALICIOUS"
print(f"Result: {label} ({max_prob * 100:.1f}% risk probability)")

feature_names = np.array(tfidf.get_feature_names_out())
doc_tfidf = np.max(chunk_scores, axis=0)
contributions = doc_tfidf * clf.weights


top_indices = np.argsort(contributions)[::-1][:20]
with open("results/output.txt", "w", encoding="utf-8") as f:
    print(f"Result: {label} ({max_prob * 100:.1f}% risk probability)", file=f)
    print("\n=== Top 20 Risk-Driving Phrases Found ===", file=f)
    for rank, idx in enumerate(top_indices, 1):
        if contributions[idx] > 0:
            print(f"{rank:2d}. {feature_names[idx]} (impact: {contributions[idx]:.4f})", file=f)
    print(f"Bias: {clf.bias:.4f} | Net Sum (z): {np.sum(contributions) + clf.bias:.4f}", file=f)
    bottom_indices = np.argsort(contributions)[:10]
    print("\n=== Top 10 Safe-Driving (Negative) Phrases Found ===", file=f)
    for rank, idx in enumerate(bottom_indices, 1):
        if contributions[idx] < 0:
            print(f"{rank:2d}. {feature_names[idx]} (impact: {contributions[idx]:.4f})", file=f)

print("Saved output to output.txt")

