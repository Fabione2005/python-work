import pandas as pd
import os

def transform_csv(chg, env):
    # Construir el nombre del archivo base
    input_filename = f"info-{chg}-{env}.csv"
    
    # Verificar que el archivo existe
    if not os.path.exists(input_filename):
        print(f"El archivo {input_filename} no existe en la carpeta actual.")
        return

    # Leer el archivo CSV de entrada
    df = pd.read_csv(input_filename)

    # Lista de columnas de ambiente dinámico (PADs)
    pads = ["GT1", "SW1", "GT3", "SW3"]

    # Crear lista para las nuevas filas
    rows = []

    for _, row in df.iterrows():
        for pad in pads:
            pad_value = row.get(pad)
            if pd.notna(pad_value):
                new_row = {
                    "Build": row["Jenkins Build Label"],
                    "Rlm_id_base": "",
                    "Rlm_id_resultado": pad_value,
                    "Env_rlm_resultado": f"{pad}{row['Type']}{row['Env']}",
                    "Deployed": False,
                    "CHG": chg,
                    "Deploy Now": True if row["Type"] == "DMS" else ""
                }
                rows.append(new_row)

    output_df = pd.DataFrame(rows)

    output_file = "builds.csv"
    if os.path.exists(output_file):
        existing_df = pd.read_csv(output_file)
        combined_df = pd.concat([existing_df, output_df], ignore_index=True)
        combined_df.to_csv(output_file, index=False)
        print(f"Se agregaron {len(rows)} filas a {output_file}")
    else:
        output_df.to_csv(output_file, index=False)
        print(f"Se creó el archivo {output_file} con {len(rows)} filas")

# Uso: cambiar por los valores reales que necesites
if __name__ == "__main__":
    chg_input = input("Ingrese el CHG (ej: CHG0008786250): ").strip()
    env_input = input("Ingrese el ENV (ej: PERF): ").strip()
    transform_csv(chg_input, env_input)
