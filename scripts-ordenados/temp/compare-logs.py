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
    with open(filepath, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["segment"] = extract_segment(row["Message"])
            rows.append(row)
    return rows

def compare_csv(file1, file2, output_file):
    rows1 = load_csv(file1)
    rows2 = load_csv(file2)

    # Crear sets con los segmentos
    segments1 = {row["segment"] for row in rows1 if row["segment"]}
    segments2 = {row["segment"] for row in rows2 if row["segment"]}

    # Diferencias
    only_in_1 = [row for row in rows1 if row["segment"] not in segments2]
    only_in_2 = [row for row in rows2 if row["segment"] not in segments1]

    # Guardar resultados en un CSV
    fieldnames = rows1[0].keys()  # usa todas las columnas del archivo original + "segment"
    with open(output_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in only_in_1:
            writer.writerow(row)
        for row in only_in_2:
            writer.writerow(row)

    print(f"Diferencias guardadas en: {output_file}")

if __name__ == "__main__":
    # Ajusta las rutas a tus archivos CSV
    compare_csv("csv-prod-logs.csv", "csv-perf-logs.csv", "output_diff.csv")
