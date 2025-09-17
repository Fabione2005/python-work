import csv
import re

def extract_segment(message):
    """Extrae el texto entre el primer ']' y el primer ')'."""
    try:
        start = message.index("]") + 1
        end = message.index(")", start)
        return message[start:end].strip()
    except ValueError:
        return None

def load_csv(filepath):
    """Carga un CSV en memoria y extrae el segmento de cada message."""
    rows = []
    with open(filepath, mode="r", encoding="utf-8-sig") as f:  # utf-8-sig limpia BOM
        reader = csv.DictReader(f)
        # Normalizar nombres de columnas (strip espacios)
        fieldnames = [name.strip() for name in reader.fieldnames]
        reader.fieldnames = fieldnames

        for row in reader:
            # Buscar campo 'Message' sin importar mayúsculas/minúsculas
            message_key = None
            for key in row.keys():
                if key.strip().lower() == "message":
                    message_key = key
                    break

            if not message_key:
                raise KeyError("No se encontró columna 'Message' en el CSV.")

            row["segment"] = extract_segment(row[message_key])
            rows.append(row)
    return rows

def compare_csv(file1, file2, output_file):
    rows1 = load_csv(file1)
    rows2 = load_csv(file2)

    segments1 = {row["segment"] for row in rows1 if row["segment"]}
    segments2 = {row["segment"] for row in rows2 if row["segment"]}

    only_in_1 = [row for row in rows1 if row["segment"] not in segments2]
    only_in_2 = [row for row in rows2 if row["segment"] not in segments1]

    # Usar fieldnames de forma segura
    fieldnames = list(rows1[0].keys())

    with open(output_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in only_in_1:
            writer.writerow(row)
        for row in only_in_2:
            writer.writerow(row)

    print(f"Diferencias guardadas en: {output_file}")

if __name__ == "__main__":
    compare_csv("csv-prod-logs.csv", "csv-perf-logs.csv", "output_diff.csv")
