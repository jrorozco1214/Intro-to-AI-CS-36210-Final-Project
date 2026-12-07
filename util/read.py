from pathlib import Path
from pypdf import PdfReader
import docx


def read_document(file_path: str | Path) -> str:
    """Read text from .txt, .pdf, or .docx agreement files."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    ext = path.suffix.lower()

    if ext == ".txt":
        return path.read_text(encoding="utf-8", errors="replace")

    if ext == ".pdf":
        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages)

    if ext == ".docx":
        doc = docx.Document(str(path))
        parts: list[str] = []
        for p in doc.paragraphs:
            if p.text.strip():
                parts.append(p.text.strip())
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return "\n\n".join(parts)

    raise ValueError(f"Unsupported file type '{ext}'. Expected .txt, .pdf, or .docx.")


if __name__ == "__main__":
    sample = read_document("sample_agreement.txt")
    print(f"Loaded {len(sample)} characters.")