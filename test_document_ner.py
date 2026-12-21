from modules.document_processor import extract_pdf_text
from modules.ner import extract_document_entities

pdf_path = input("Enter PDF path: ")

pages = extract_pdf_text(pdf_path)
entities = extract_document_entities(pdf_path, pages)

for entity in entities:
    print(entity)
