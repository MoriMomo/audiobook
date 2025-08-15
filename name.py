import pyttsx3
from PyPDF2 import PdfReader
from tkinter import Tk
from tkinter.filedialog import askopenfilename
import re

def clean_pdf_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\r", "\n")
    text = text.replace("\u00ad", "")  # remove soft hyphen
    text = re.sub(r"-\s*\n\s*", "", text)  # join words split by hyphen at line end
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)  # single newlines -> space
    text = re.sub(r"[ \t]{2,}", " ", text)  # collapse spaces
    # merge spaced letters: "e x a m p l e" -> "example"
    text = re.sub(r"\b(?:[A-Za-z]\s){2,}[A-Za-z]\b", lambda m: m.group(0).replace(" ", ""), text)
    return text.strip()

# hide the root window and ask for a PDF
root = Tk()
root.withdraw()
book = askopenfilename(title="Select a PDF", filetypes=[("PDF files", "*.pdf")])
if not book:
    raise SystemExit("No file selected")

engine = pyttsx3.init()
engine.setProperty("rate", 170)  # optional: adjust speed

with open(book, "rb") as f:
    reader = PdfReader(f)
    if getattr(reader, "is_encrypted", False):
        try:
            reader.decrypt("")
        except Exception:
            raise SystemExit("PDF is encrypted; cannot read")

    for page in reader.pages:
        text = page.extract_text() or ""
        text = clean_pdf_text(text)
        if text:
            engine.say(text)

engine.runAndWait()
