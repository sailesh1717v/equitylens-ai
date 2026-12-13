from ingestion.pdf_loader import load_pdf

file_path='data/raw/equitylens_sample.pdf'
pages=load_pdf(file_path)

for page in pages:
    print(f"\nPage Number: {page['page_number']}")
    print(page["text"])