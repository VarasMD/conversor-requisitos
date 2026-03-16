from io import BytesIO
from docx import Document


def extract_text_from_docx(file) -> str:
    """
    Extracts plain text from a .docx file.
    `file` can be a file path (str/Path) or a file-like object (e.g. BytesIO from Streamlit uploader).
    Returns a single string with all paragraph text joined by newlines.
    """
    if isinstance(file, (str,)):
        doc = Document(file)
    else:
        doc = Document(BytesIO(file.read()))

    paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
    return "\n".join(paragraphs)
