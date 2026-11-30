import os
import joblib
import util.read as read
import util.clean as clean
from util.logistic import LogisticReg
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report
import numpy as np


def load_folder(folder_path, label):
    texts, labels = [], []
    for filename in os.listdir(folder_path):
        filepath = os.path.join(folder_path, filename)
        if filename.endswith(".txt"):
            chunks = read.read_chunks(filepath)
        elif filename.endswith(".pdf"):
            chunks = read.read_pdf_chunks(filepath, pages_per_chunk=3)
        else:
            continue
        cleaned_txt = " ".join(clean.clean_text(c) for c in chunks)
        texts.append(cleaned_txt)
        labels.append(label)
    return texts, labels

# def load_folder(folder_path, label):
#     texts, labels = [], []
#     for filename in os.listdir(folder_path):
#         filepath = os.path.join(folder_path, filename)
#         if filename.endswith(".txt"):
#             chunks = read.read_chunks(filepath, chunk_size=60)
#         elif filename.endswith(".pdf"):
#             chunks = read.read_pdf_chunks(filepath, pages_per_chunk=1)
#         else:
#             continue

#         for c in chunks:
#             cleaned = clean.clean_text(c)
#             if cleaned.strip():
#                 texts.append(cleaned)
#                 labels.append(label)
#     return texts, labels


mal_texts, mal_labels = load_folder("data/malicious", 1)
safe_texts, safe_labels = load_folder("data/non_malicious", 0)

x = mal_texts + safe_texts
y = np.array(mal_labels + safe_labels)

X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42, stratify=y)

tdidf = TfidfVectorizer(ngram_range=(1,3), max_features=1000, sublinear_tf=True, min_df=2, max_df=0.85)
X_train_tdidf = tdidf.fit_transform(X_train).toarray()
X_test_tdidf = tdidf.transform(X_test).toarray()

clf = LogisticReg(lr=3.0, epochs=5000, λ=0.0005)
clf.plug(X_train_tdidf, y_train)

predictions = clf.predict(X_test_tdidf)
print(classification_report(y_test, predictions, target_names=["Non-Malicious", "Malicious"]))

feature_names = np.array(tdidf.get_feature_names_out())
top_20_idx = np.argsort(clf.weights)[::-1][:50]

with open("results/list.txt", "w", encoding="utf-8") as f:
    print("\n=== Top 50 Risk-Driving Phrases Found ===", file=f)
    for rank, idx in enumerate(top_20_idx, 1):
        if clf.weights[idx] > 0:
            print(f"{rank:2d}. {feature_names[idx]} (impact: {clf.weights[idx]:.4f})", file=f)

print("Saved output to output.txt")

os.makedirs("models", exist_ok=True)
joblib.dump(tdidf, "models/tfidf.joblib")
joblib.dump(clf, "models/clf.joblib")
print("\nSaved models/tfidf.joblib and models/clf.joblib")