# encoding: utf-8
import os
import sys
import json
from tempfile import NamedTemporaryFile
import pandas as pd

def extract_tables_from_excel(img_bytes: bytes):
    try:
        # Lire toutes les feuilles (sheets) du fichier Excel
        tmp = NamedTemporaryFile(suffix=".jpg", delete=False)
        tmp.write(img_bytes)
        tmp.close()
        xls = pd.read_excel(tmp.name, sheet_name=None)

        all_tables = []
        for sheet_name, df in xls.items():
            # Remplace les NaN par des chaînes vides pour JSON
            cleaned_rows = df.fillna("").astype(str).values.tolist()
            if cleaned_rows:
                all_tables.append({
                    "sheet": sheet_name,
                    "rows": cleaned_rows
                })

        os.remove(tmp.name)
        return all_tables
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Chemin du fichier Excel requis."}))
        sys.exit(1)

    excel_file = sys.argv[1]
    result = extract_tables_from_excel(excel_file)
    print(json.dumps(result, ensure_ascii=False))
