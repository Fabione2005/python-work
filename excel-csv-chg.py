import csv
import os
import re
import pandas as pd

def load_excel(file_path, sheet_name):
    """Carga la hoja específica del archivo Excel en un DataFrame."""
    df = pd.read_excel(file_path, sheet_name=sheet_name, dtype=str)
    return df.fillna('')

def process_excel_data(df):
    """Procesa los datos del Excel y los estructura en el formato adecuado."""
    result = {}
    env_columns = [col for col in df.columns if re.match(r'^(GT\d|SW\d)', col)]
    env_type = 'PERF' if 'PERF' in env_columns[0] else 'PROD'
    
    for _, row in df.iterrows():
        build = row['Jenkins Build Label'].strip()
        if not build:
            continue
        
        type_value = 'DMS' if '.cfg.' in build else 'ECS'
        
        if build not in result:
            result[build] = {
                'Jenkins Build Label': build,
                'Type': type_value,
                'Env': env_type,
                'GT1': '', 'SW1': '', 'GT3': '', 'SW3': ''
            }
        
        for col in env_columns:
            env_key = col[:3]  # Extrae los primeros tres caracteres
            if row[col] and row[col] != 'N/A':
                result[build][env_key] = row[col]
    
    return list(result.values())

def save_to_csv(data, chg_value):
    """Guarda la información en un archivo CSV, agregando datos si el archivo ya existe."""
    if not data:
        print("No hay datos para guardar.")
        return
    
    env = data[0]['Env']  # Se asume que todos los valores en 'Env' son iguales
    file_name = f'info-{chg_value}-{env}.csv'
    file_path = os.path.join(os.getcwd(), file_name)
    
    file_exists = os.path.exists(file_path)
    fieldnames = ['Jenkins Build Label', 'Type', 'Env', 'GT1', 'SW1', 'GT3', 'SW3']
    
    with open(file_path, mode='a' if file_exists else 'w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerows(data)
    
    print(f'Archivo guardado como: {file_name}')

if __name__ == "__main__":
    CHG = "CHG1234"  # Reemplazar con el valor dinámico recibido como parámetro
    file_path = "/mnt/data/chg-auto.xlsx"
    sheet_name = CHG  # Se usa el nombre de la hoja correspondiente al CHG
    
    df = load_excel(file_path, sheet_name)
    processed_data = process_excel_data(df)
    save_to_csv(processed_data, CHG)
