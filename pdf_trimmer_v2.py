import re
from difflib import SequenceMatcher
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

""" A much more refined and edge-case considerate version
"""
def find_pdf():
    raw_name = input("Input PDF file name: ").strip()
    file_path = Path(raw_name)

    if file_path.suffix.lower() != ".pdf":
        file_path = Path(f"{raw_name}.pdf")

    try:
        return PdfReader(file_path), file_path

    except FileNotFoundError:
        print(f"Cannot find a PDF named '{file_path}'.")

    except PermissionError:
        print(f"Permission denied when opening '{file_path}'.")

    except PdfReadError:
        print(f"'{file_path}' does not appear to be a valid readable PDF.")

    return None, None


def normalise_text(text):
    if not text:
        return ""

    # Remove lines that contain only a page number.
    text = re.sub(r"^\s*\d+\s*$", "", text, flags=re.MULTILINE)

    # Make whitespace differences less important.
    return " ".join(text.lower().split())


def compare(current_text, next_text):
    if not current_text or not next_text:
        return False

    # Completely identical extracted text.
    if current_text == next_text:
        return True

    current_words = current_text.split()
    next_words = next_text.split()

    # Short titles are too easy to match accidentally.
    if len(current_words) < 8:
        return False

    matcher = SequenceMatcher(
        None,
        current_words,
        next_words,
        autojunk=False
    )

    matching_words = sum(
        block.size for block in matcher.get_matching_blocks()
    )

    # How much of the old slide remains in the next slide?
    preserved_ratio = matching_words / len(current_words)

    # Avoid matching a tiny slide with a massively larger unrelated slide.
    growth_ratio = len(next_words) / len(current_words)

    return preserved_ratio >= 0.90 and 0.8 <= growth_ratio <= 2.5


def main():
    reader = None

    while reader is None:
        reader, input_path = find_pdf()

    number_of_pages = len(reader.pages)
    writer = PdfWriter()

    # Extract once rather than repeatedly extracting inside compare().
    page_texts = [
        normalise_text(page.extract_text())
        for page in reader.pages
    ]

    current = 0

    while current < number_of_pages:
        final_page = current

        while final_page + 1 < number_of_pages:
            if compare(
                page_texts[final_page],
                page_texts[final_page + 1]
            ):
                final_page += 1
            else:
                break

        writer.add_page(reader.pages[final_page])

        if final_page > current:
            # Display normal human page numbers rather than zero-based indexes.
            print(
                f"Collapsed pages {current + 1}-{final_page + 1}; "
                f"kept page {final_page + 1}."
            )

        current = final_page + 1

    output_path = input_path.with_name(
        f"{input_path.stem}_trimmed.pdf"
    )

    with output_path.open("wb") as output_file:
        writer.write(output_file)

    print(f"Saved trimmed PDF as '{output_path}'.")


if __name__ == "__main__":
    main()