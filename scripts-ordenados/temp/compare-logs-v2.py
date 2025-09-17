import csv
import os
from datetime import datetime

def extract_segment(message):
    """Extrae el texto entre el primer ']' y el primer ':'."""
    try:
        start = message.index("]") + 1
        end = message.index(":", start)
        return message[start:end].strip()
    except ValueError:
        return None

def load_csv(filepath):
    """Carga un CSV en memoria y extrae el segmento de cada message."""
    rows = []
    with open(filepath, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        # Normalizar encabezados
        reader.fieldnames = [name.strip() for name in reader.fieldnames]
        for row in reader:
            # Buscar campo message
            message_key = next((k for k in row if k.strip().lower() == "message"), None)
            if not message_key:
                raise KeyError("No se encontró columna 'Message' en el CSV.")
            row["segment"] = extract_segment(row[message_key])
            rows.append(row)
    return rows

def count_segments(rows):
    """Cuenta ocurrencias de cada segmento."""
    counts = {}
    for row in rows:
        seg = row.get("segment")
        if seg:
            counts[seg] = counts.get(seg, 0) + 1
    return counts

def compare_and_export(file1, file2):
    # Detectar cuál es perf y cuál es prod
    if "perf" in file1.lower():
        perf_file, prod_file = file1, file2
    else:
        perf_file, prod_file = file2, file1

    rows_perf = load_csv(perf_file)
    rows_prod = load_csv(prod_file)

    counts_perf = count_segments(rows_perf)
    counts_prod = count_segments(rows_prod)

    results = []

    for seg, count_p in counts_perf.items():
        count_r = counts_prod.get(seg, 0)
        if count_p > count_r:  # Solo si PERF tiene más
            for row in rows_perf:
                if row["segment"] == seg:
                    row_copy = dict(row)
                    row_copy["count_perf"] = count_p
                    row_copy["count_prod"] = count_r
                    results.append(row_copy)

    if results:
        # Generar nombre único con timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"output_diff_{timestamp}.csv"

        fieldnames = list(results[0].keys())
        with open(output_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)

        print(f"Archivo generado: {output_file} con {len(results)} filas")
    else:
        print("No se encontraron diferencias para exportar.")

if __name__ == "__main__":
    compare_and_export("csv-prod-logs.csv", "csv-perf-logs.csv")
