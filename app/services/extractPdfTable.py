# encoding: utf-8
import sys
import json
import pdfplumber

def extract_tables_from_pdf(pdf_path):
    all_tables = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            for table_index, table in enumerate(tables):
                clean_table = []
                for row in table:
                    # Ignore entirely empty rows
                    if any(cell and cell.strip() for cell in row):
                        clean_row = [cell.strip() if cell else "" for cell in row]
                        clean_table.append(clean_row)

                if clean_table:
                    all_tables.append({
                        "page": page_num,
                        "table_index": table_index,
                        "rows": clean_table
                    })

    return all_tables


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Chemin du fichier PDF requis."}))
        sys.exit(1)

    pdf_file = sys.argv[1]
    try:
        result = extract_tables_from_pdf(pdf_file)
        print(json.dumps(result, ensure_ascii=False))
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)
