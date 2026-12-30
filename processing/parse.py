import io, re
import pdfplumber, pytesseract
from docx import Document
from docx.table import Table

INJECTION = re.compile(r"ignore (all )?(previous|prior) instructions|note to ai", re.I)

def extract(data, ext):
    if ext == ".txt":
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            return data.decode("latin-1")
    if ext == ".pdf":
        pages = []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for p in pdf.pages:
                text = p.extract_text() or ""
                if len(text.strip()) < 20:  # scanned page, so use OCR
                    text = pytesseract.image_to_string(p.to_image(resolution=200).original)
                pages.append(text)
        return "\n".join(pages)
    if ext == ".docx":
        out = []
        for block in Document(io.BytesIO(data)).iter_inner_content():
            if isinstance(block, Table):
                head = [c.text.strip() for c in block.rows[0].cells]
                for row in block.rows[1:]:
                    out.append(", ".join(f"{h}: {c.text.strip()}" for h, c in zip(head, row.cells)))
            elif block.style.name.startswith(("Heading", "Title")):
                out.append("# " + block.text)
            else:
                out.append(block.text)
        return "\n".join(out)
    raise ValueError(f"unsupported type {ext}")

def chunk(text, size=180):
    lines = [" ".join(l.split()) for l in text.splitlines()]
    lines = [l for l in lines if l and not INJECTION.search(l)]
    chunks, cur, header = [], [], ""
    for line in lines:
        if "Hotel" in line and "Meals" in line:
            header = line
        heading = line.startswith("#") or re.match(r"Section \d+:", line)
        words = sum(len(l.split()) for l in cur)
        if cur and (words + len(line.split()) > size or (heading and words > 60)):
            chunks.append("\n".join(cur))
            cur = [header] if header and re.match(r"G\d", line) else []
        cur.append(line)
    if cur:
        chunks.append("\n".join(cur))
    return chunks
