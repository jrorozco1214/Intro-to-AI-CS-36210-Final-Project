# Terms of Service & Agreement Risk Classifier

A lightweight, interpretable NLP pipeline built with **TF-IDF** and **Logistic Regression** to detect potentially predatory, unfair, or one-sided ("malicious") clauses in Terms of Service (ToS), End User License Agreements (EULAs), and legal contracts—without relying on heavy pre-trained language models.

---

## Overview

Most users accept Terms of Service agreements without reading them, exposing themselves to hidden traps such as forced individual arbitration, class-action waivers, unilateral retroactive term changes, perpetual content/AI-training licenses, sweeping liability disclaimers, and strict no-refund auto-renewals.

This project parses raw contract documents (`.txt`, `.pdf`, `.docx`), segments them into logical clauses/paragraphs, scores each paragraph using a legal-aware TF-IDF + Logistic Regression model, aggregates those scores into a length-stable document risk probability, and outputs the top contributing phrases driving the classification.

---

## Key Features

* **Multi-Format Ingestion (`util/read.py`):** Reads plain text (`.txt`), PDF (`.pdf`), and Word (`.docx`) agreements.
* **Layout-Aware Clause Segmentation (`util/segment.py`):** Handles standard blank-line paragraphs as well as dense, hard-wrapped contracts containing numbered section headings (e.g., `1. Who are we?`), standalone page numbers, and single-newline formatting.
* **Legal-Aware Text Normalization (`util/clean.py`):** Normalizes monetary amounts (`[AMOUNT]`), deadlines (`[DEADLINE]`), and identifiers (`[IDENTIFIER]`) while preserving high-signal legal modifiers (such as `no`, `not`, `without`, `never`, `sole`, and `waive`) during stopword filtering.
* **Interpretable Classical ML (`train.py`):** Uses a `scikit-learn` `Pipeline` combining `TfidfVectorizer` (`ngram_range=(1, 3)`, `sublinear_tf=True`) with class-balanced `LogisticRegression`, splitting train/test sets by `documentID` to prevent data leakage.
* **Length-Stable Document Risk Scoring (`Main.py`):** Aggregates paragraph-level probabilities using a blend of peak risk (`max_prob`), elevated-paragraph severity (`mean` of paragraphs $\ge 0.50$), and overall average risk (`mean_prob`), avoiding document-length inflation.
* **Phrase-Level Explainability (`Main.py`):** Extracts and deduplicates the top 20 positive-weight n-grams contributing to a document's risk score.

---

## Project Structure

```text
├── Data/
│   ├── malicious/               # Raw training agreements with high-risk clauses
│   └── non-malicious/           # Raw training agreements with fair/standard terms
│   └── test/                     
│         └── malicious/         # Raw testing agreements with high/medium risk phrases
│         └── non-malicious/     # Raw testing agreements with low/medium risk phrases
├── model/
│   └── agreement_classifier.joblib
├── output/
│   └── output.txt               # output result/prediction on a file on which the model was run (through Main.py)
├── util/
│   ├── read.py                  # .txt, .pdf, and .docx text extraction
│   ├── segment.py               # Paragraph, numbered-section, and sentence-group splitter
│   └── clean.py                 # Text cleaning and entity/value normalization
├── labeled_paragraphs.csv       # Labeled paragraph dataset (documentID, paragraphID, text, label)
├── train.py                     # Model training, cross-document evaluation, and artifact export
├── Main.py                      # CLI inference script for analyzing new agreements
