from __future__ import annotations

import argparse
from pathlib import Path

from pypdf import PdfReader


def extract_pdf(pdf_path: Path, output_path: Path) -> tuple[int, int]:
    reader = PdfReader(pdf_path)
    sections: list[str] = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        sections.append(f"\n\n===== PAGE {page_number} =====\n\n{text.strip()}\n")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    content = "".join(sections)
    output_path.write_text(content, encoding="utf-8")
    return len(reader.pages), len(content)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract searchable text from PDF papers.")
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()

    pdf_files = sorted(args.input_dir.glob("*.pdf"))
    if not pdf_files:
        raise SystemExit(f"No PDF files found in {args.input_dir}")

    for pdf_path in pdf_files:
        output_path = args.output_dir / f"{pdf_path.stem}.txt"
        pages, characters = extract_pdf(pdf_path, output_path)
        print(f"{pdf_path.name}: {pages} pages, {characters} characters")


if __name__ == "__main__":
    main()
