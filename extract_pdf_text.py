from pathlib import Path
from pypdf import PdfReader

root = Path(__file__).parent
out = root / "readability_analysis_results" / "extracted_text"
out.mkdir(parents=True, exist_ok=True)

for folder in ("ChatGPT Free", "Gemini Free", "Gemini Pro (Neon High)"):
    for pdf in sorted((root / folder).glob("*.pdf")):
        reader = PdfReader(str(pdf))
        text = "\n\n--- PAGE BREAK ---\n\n".join(page.extract_text() or "" for page in reader.pages)
        (out / f"{pdf.stem}.txt").write_text(text, encoding="utf-8")
        print(f"{pdf.relative_to(root)}: {len(reader.pages)} pages, {len(text)} chars")
