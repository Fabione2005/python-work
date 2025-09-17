import pandas as pd
import re

def extract_segment(msg):
    """
    Extrae el texto entre el primer ']' y el primer ')'.
    Excluye los símbolos pero conserva todo lo intermedio.
    """
    match = re.search(r"\](.*?)\)", msg)
    if match:
        return match.group(1).strip()
    return msg.strip()

def compare_logs(file1, file2, output_file):
    # Leer CSVs
    df1 = pd.read_csv(file1)
    df2 = pd.read_csv(file2)

    # Extraer segmento clave
    df1["segment"] = df1["Message"].apply(extract_segment)
    df2["segment"] = df2["Message"].apply(extract_segment)

    # Crear sets de segmentos
    set1 = set(df1["segment"])
    set2 = set(df2["segment"])

    # Detectar segmentos únicos
    unique1 = set1 - set2  # Solo en archivo 1
    unique2 = set2 - set1  # Solo en archivo 2

    # Filtrar filas originales
    diff1 = df1[df1["segment"].isin(unique1)]
    diff2 = df2[df2["segment"].isin(unique2)]

    # Unir diferencias
    result = pd.concat([diff1, diff2])

    # Guardar a CSV
    result.to_csv(output_file, index=False)
    print(f"Diferencias guardadas en {output_file}")
    print(f"Únicos en {file1}: {len(diff1)}")
    print(f"Únicos en {file2}: {len(diff2)}")

# Ejemplo de uso
compare_logs("csv-perf-logs.csv", "csv-prod-logs.csv", "diff-logs-output.csv")
