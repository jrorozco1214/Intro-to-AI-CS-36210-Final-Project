import csv
import re
from pathlib import Path
from util.clean import clean_text
from util.read import read_document

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def collect_agreement_files(
    data_dir: str | Path = "Data",
    subfolders: tuple[str, ...] = ("malicious", "non-malicious"),
    recursive: bool = True,
) -> list[tuple[Path, str]]:
    """Return (file_path, folder_label) pairs from Data/malicious and Data/non-malicious."""
    base_path = Path(data_dir)
    collected: list[tuple[Path, str]] = []

    for folder_name in subfolders:
        folder_path = base_path / folder_name
        if not folder_path.exists():
            continue

        iterator = folder_path.rglob("*") if recursive else folder_path.iterdir()
        for path in sorted(iterator):
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
                collected.append((path, folder_name))

    return collected


def _split_long_block(text: str, min_words: int = 8, target_words: int = 45) -> list[str]:
    """Split a single long text block into ~target_words clause/sentence chunks."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\\s+(?=[A-Z0-9\\[(])", text.strip()) if s.strip()]
    if len(sentences) <= 1:
        return [text.strip()] if len(text.split()) >= min_words else []

    chunks: list[str] = []
    buf: list[str] = []
    buf_words = 0

    for sent in sentences:
        w_count = len(sent.split())
        buf.append(sent)
        buf_words += w_count
        if buf_words >= target_words:
            chunks.append(" ".join(buf))
            buf = []
            buf_words = 0

    if buf:
        if chunks and len(buf) == 1 and buf_words < 12:
            chunks[-1] = f"{chunks[-1]} {buf[0]}"
        else:
            chunks.append(" ".join(buf))

    return [c for c in chunks if len(c.split()) >= min_words]


SECTION_HEADING_RE = re.compile(r"^\d{1,3}\.\s+\S")
PAGE_NUMBER_RE = re.compile(r"^\d{1,4}$")


def split_into_paragraphs(raw_text: str, min_words: int = 8) -> list[str]:
    """Split multi-line contract text into meaningful paragraphs, handling numbered sections and wraps."""
    if not raw_text or not raw_text.strip():
        return []

    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n").strip()

    # First try explicit blank-line paragraphs
    raw_blocks = re.split(r"\n\s*\n+", normalized)
    paragraphs: list[str] = []

    for block in raw_blocks:
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        current: list[str] = []

        for ln in lines:
            if PAGE_NUMBER_RE.match(ln):
                continue
            # Start a new paragraph on numbered headings (e.g., "12. When you purchase...")
            if SECTION_HEADING_RE.match(ln) and current:
                merged = " ".join(current).strip()
                if len(merged.split()) >= min_words:
                    paragraphs.append(merged)
                current = [ln]
            else:
                current.append(ln)

        if current:
            merged = " ".join(current).strip()
            if len(merged.split()) >= min_words:
                paragraphs.append(merged)

    # Fallback if still only 1 long block: chunk into ~45-word sentence groups
    if len(paragraphs) == 1 and len(paragraphs[0].split()) >= 75:
        chunked = _split_long_block(paragraphs[0], min_words=min_words, target_words=45)
        if len(chunked) > 1:
            return chunked

    return paragraphs


def segment_documents(
    items: list[tuple[Path, str] | str | Path],
    output_csv: str | Path = "paragraphs_to_label.csv",
    clean_during_segment: bool = True,
    prefill_label_from_folder: bool = False,
    min_words: int = 8,
) -> Path:
    """Write segmented paragraphs to CSV with headers: documentID,paragraphID,text,label."""
    out_path = Path(output_csv)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["documentID", "paragraphID", "text", "label"])
        writer.writeheader()

        for entry in items:
            if isinstance(entry, tuple):
                path, folder_label = entry[0], entry[1]
            else:
                path, folder_label = Path(entry), ""

            doc_id = path.stem
            raw_text = read_document(path)
            raw_paragraphs = split_into_paragraphs(raw_text, min_words=min_words)

            for idx, para in enumerate(raw_paragraphs, start=1):
                final_text = clean_text(para) if clean_during_segment else para
                if not final_text:
                    continue

                row_label = folder_label if prefill_label_from_folder else ""
                writer.writerow(
                    {
                        "documentID": doc_id,
                        "paragraphID": f"{doc_id}_p{idx:04d}",
                        "text": final_text,
                        "label": row_label,
                    }
                )

    return out_path


if __name__ == "__main__":
    files_with_folders = collect_agreement_files(
        data_dir="Data",
        subfolders=("malicious", "non-malicious"),
        recursive=True,
    )

    if not files_with_folders:
        print("No .txt, .pdf, or .docx files found under Data/malicious or Data/non-malicious.")
    else:
        out = segment_documents(
            items=files_with_folders,
            output_csv="paragraphs_to_label.csv",
            clean_during_segment=True,
            prefill_label_from_folder=False,
        )
        print(f"Processed {len(files_with_folders)} files into {out}")