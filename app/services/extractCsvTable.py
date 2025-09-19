# encoding: utf-8
import sys
import json
import pandas as pd

def extract_tables_from_csv(file_path):
    try:
        try:
            df = pd.read_csv(file_path)
        except Exception:
            df = pd.read_csv(file_path, delimiter=';')  # fallback si CSV avec point-virgule

        cleaned_rows = df.fillna("").astype(str).values.tolist()

        return [{
            "sheet": "CSV",
            "rows": cleaned_rows
        }]
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Chemin du fichier CSV requis."}))
        sys.exit(1)

    csv_file = sys.argv[1]
    result = extract_tables_from_csv(csv_file)
    print(json.dumps(result, ensure_ascii=False))
