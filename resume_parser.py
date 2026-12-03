import pdfplumber
from docx import Document
import os


def extract_text_from_pdf(file_path):
    """
    Extract text from a PDF resume.
    """
    text = ""

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    return text


def extract_text_from_docx(file_path):
    """
    Extract text from a DOCX resume.
    """
    document = Document(file_path)

    parts = [p.text for p in document.paragraphs if p.text]

    # Also read text from tables since many resumes use table layouts
    for table in document.tables:
        for row in table.rows:
            row_text = " ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)

    return "\n".join(parts) + ("\n" if parts else "")


def parse_resume(file_path):
    """
    Detect resume type and extract text.
    Supports:
        - PDF
        - DOCX
    """

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return extract_text_from_pdf(file_path)

    elif extension == ".docx":
        return extract_text_from_docx(file_path)

    else:
        raise ValueError("Unsupported file format. Please upload PDF or DOCX.")