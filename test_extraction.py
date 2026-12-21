
from modules.document_processor import extract_pdf_text

pdf_path = input("Enter the PDF path: ")

pages = extract_pdf_text(pdf_path)

for page in pages:
    print(f"\n--- PAGE {page['page']} ---")
    print(page["text"][:1000])

print("\nPDF extraction completed.")
