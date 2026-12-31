
from pypdf import PdfReader

# Read the PDF file
reader = PdfReader("sample.pdf")

# Extract text from every page
for page_number, page in enumerate(reader.pages, start=1):
    text = page.extract_text()

    print(f"\n--- Page {page_number} ---")
    print(text)
