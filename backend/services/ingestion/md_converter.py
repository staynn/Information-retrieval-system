from pathlib import Path
import pymupdf
from docx import Document as DocxDocument
from docx.text.paragraph import Paragraph
from docx.table import Table
def _docx_to_markdown(file_path: str) -> str:
    """Converts a .docx file into clean Markdown using python-docx."""
    doc = DocxDocument(file_path)
    md_lines = []

    for block in doc.iter_inner_content():
        if isinstance(block, Paragraph):
            text = block.text.strip()
            if not text:
                continue
            style_name = block.style.name.lower()
            if style_name.startswith("heading"):
                digits = "".join(ch for ch in style_name if ch.isdigit())
                level = min(int(digits), 6) if digits else 1
                md_lines.append(f"{'#' * level} {text}")
            else:
                md_lines.append(text)
        elif isinstance(block, Table):
            rows = [[cell.text.strip().replace("\n", " ") for cell in row.cells] for row in block.rows]
            if rows:
                header = "| " + " | ".join(rows[0]) + " |"
                separator = "| " + " | ".join(["---"] * len(rows)) + " |"
                body = ["| " + " | ".join(r) + " |" for r in rows[1:]]
                md_lines.append("\n".join([header, separator, *body]))

    return "\n\n".join(md_lines)


def _pdf_page_to_markdown(page: pymupdf.Page) -> str:
    """Extracts Markdown from a PyMuPDF page, preserving headings via font size."""
    try:
        return page.get_text("markdown")
    except Exception:
        blocks = page.get_text("dict")["blocks"]
        lines_out = []
        for b in blocks:
            if "lines" not in b:
                continue
            for line in b["lines"]:
                spans = line["spans"]
                text = "".join(s["text"] for s in spans).strip()
                if not text:
                    continue
                max_size = max(s["size"] for s in spans)
                if max_size >= 18:
                    lines_out.append(f"# {text}")
                elif max_size >= 14:
                    lines_out.append(f"## {text}")
                elif max_size >= 12.5:
                    lines_out.append(f"### {text}")
                else:
                    lines_out.append(text)
        return "\n\n".join(lines_out)


def convert_to_markdown(file_path: str) -> list[dict]:
    """
    Returns [{"page": int, "markdown": str}, ...]
    - PDFs: 1-based page numbers (1, 2, 3...)
    - DOCX / MD / TXT: page = 0
    """
    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        pages = []
        with pymupdf.open(file_path) as doc:
            for page_index, page in enumerate(doc):
                md_text = _pdf_page_to_markdown(page).strip()
                if md_text:
                    pages.append({
                        "page": page_index + 1,  # 1-based page number
                        "markdown": md_text
                    })
        return pages

    if ext == ".docx":
        return [{"page": 0, "markdown": _docx_to_markdown(file_path)}]

    if ext in {".md", ".txt"}:
        with open(file_path, "r", encoding="utf-8") as f:
            return [{"page": 0, "markdown": f.read()}]

    raise ValueError(f"Unsupported file type: {ext}")

