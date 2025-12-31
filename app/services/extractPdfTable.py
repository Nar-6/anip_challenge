# encoding: utf-8
import os
import sys
import json
from tempfile import NamedTemporaryFile
import pdfplumber

def extract_tables_from_pdf(img_bytes: bytes):
    all_tables = []

    tmp = NamedTemporaryFile(suffix=".jpg", delete=False)
    tmp.write(img_bytes)
    tmp.close()

    with pdfplumber.open(tmp.name) as pdf:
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

    os.remove(tmp.name)
    return all_tables


def extract_text_lines_from_pdf(pdf_bytes: bytes):
    """
    Retourne le texte du PDF ligne par ligne pour chaque page.
    
    :param pdf_bytes: Contenu du PDF sous forme de bytes
    :return: Liste de dictionnaires {"page": num, "lines": [...]}
    """
    result = []

    tmp = NamedTemporaryFile(suffix=".pdf", delete=False)
    tmp.write(pdf_bytes)
    tmp.close()

    try:
        with pdfplumber.open(tmp.name) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                # Séparer le texte en lignes
                lines = [line.strip() for line in text.splitlines() if line.strip()]
                result.append({
                    "page": page_num,
                    "lines": lines
                })
    finally:
        os.remove(tmp.name)

    return result


def extract_pdf_structure(pdf_bytes: bytes):
    """
    Retourne une structure combinant texte et tableaux pour chaque page du PDF.
    """
    result = []

    tmp = NamedTemporaryFile(suffix=".pdf", delete=False)
    tmp.write(pdf_bytes)
    tmp.close()

    try:
        with pdfplumber.open(tmp.name) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                # -----------------
                # Tables
                # -----------------
                tables = []
                for table_index, table in enumerate(page.extract_tables()):
                    clean_table = []
                    for row in table:
                        if any(cell and cell.strip() for cell in row):
                            clean_row = [cell.strip() if cell else "" for cell in row]
                            clean_table.append(clean_row)
                    if clean_table:
                        tables.append({
                            "table_index": table_index,
                            "rows": clean_table,
                            "bbox": getattr(table, 'bbox', None)  # si bbox dispo
                        })

                # -----------------
                # Texte ligne par ligne
                # -----------------
                lines = []
                page_text = page.extract_text() or ""
                for line in page_text.splitlines():
                    line = line.strip()
                    if line:
                        # Optionnel : récupérer la position approximative de la ligne
                        lines.append({
                            "line": line,
                            "x0": None, "y0": None, "x1": None, "y1": None
                        })

                result.append({
                    "page": page_num,
                    "tables": tables,
                    "text_lines": lines
                })
    finally:
        os.remove(tmp.name)

    return result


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
