from pypdf import PdfReader

#reading

def read_txt(path):
    with open(path, "r", encoding="utf-8") as file:
        return file.read()

def read_pdf(path):
    reader = PdfReader(path)

    text = []

    for page in reader.pages:
        text.append(page.extract_text())

    return "\n".join(text)