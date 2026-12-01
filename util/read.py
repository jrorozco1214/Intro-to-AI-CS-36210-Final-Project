from pypdf import PdfReader

def read_txt(path):
    with open(path, "r", encoding="utf-8") as file:
        return file.read()

def read_pdf(path):
    reader = PdfReader(path)

    text = []

    for page in reader.pages:
        text.append(page.extract_text())

    return "\n".join(text)

def read_chunks(path, chunk_size = 250):
    chunks = []
    curr = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for i, line in enumerate(f, 1):
            curr.append(line)
            if i % chunk_size == 0:
                chunks.append("".join(curr))
                curr = []
        if curr:
            chunks.append("".join(curr))
    return chunks

def read_pdf_chunks(path, pages_per_chunk=3):
    reader = PdfReader(path)
    chunks, curr = [], []
    for i, page in enumerate(reader.pages, 1):
        curr.append(page.extract_text() or "")
        if i % pages_per_chunk == 0:
            chunks.append("\n".join(curr))
            curr = []
    if curr:
        chunks.append("\n".join(curr))
    return chunks