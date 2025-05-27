import csv
import os
import re
import openpyxl  # no usado directamente pero lo dejamos si lo necesitas en utils
from utils import *  # suponiendo que tienes funciones auxiliares ahí

# Parámetros en duro
CHG = "CHG0008786250"
ENV = "PERF"
INPUT_FILENAME = f"info-{CHG}-{ENV}.csv"
OUTPUT_FILENAME = "builds.csv"

# Campos de ambientes dinámicos
PADS = ["GT1", "SW1", "GT3", "SW3"]

# Verificar existencia del archivo de entrada
if not os.path.exists(INPUT_FILENAME):
    print(f"Archivo {INPUT_FILENAME} no encontrado.")
    exit(1)

# Leer archivo base CSV
with open(INPUT_FILENAME, mode='r', newline='', encoding='utf-8') as infile:
    reader = csv.DictReader(infile)
    builds_rows = []

    for row in reader:
        build_label = row["Jenkins Build Label"]
        build_type = row["Type"]
        build_env = row["Env"]

        for pad in PADS:
            pad_id = row.get(pad)
            if pad_id and pad_id.strip():
                builds_rows.append({
                    "Build": build_label,
                    "Rlm_id_base": "",
                    "Rlm_id_resultado": pad_id,
                    "Env_rlm_resultado": f"{pad}{build_type}{build_env}",
                    "Deployed": "False",
                    "CHG": CHG,
                    "Deploy Now": "True" if build_type == "DMS" else ""
                })

# Escribir o actualizar builds.csv
file_exists = os.path.exists(OUTPUT_FILENAME)
with open(OUTPUT_FILENAME, mode='a' if file_exists else 'w', newline='', encoding='utf-8') as outfile:
    fieldnames = ["Build", "Rlm_id_base", "Rlm_id_resultado", "Env_rlm_resultado", "Deployed", "CHG", "Deploy Now"]
    writer = csv.DictWriter(outfile, fieldnames=fieldnames)

    if not file_exists:
        writer.writeheader()
    
    writer.writerows(builds_rows)

print(f"Archivo {OUTPUT_FILENAME} actualizado con {len(builds_rows)} filas nuevas.")
