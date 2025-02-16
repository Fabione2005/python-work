import csv
import os
import re

def load_csv(file_path):
    """Carga el archivo CSV en una lista de diccionarios."""
    with open(file_path, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        return list(reader)

def filter_and_group_data(rows):
    """Filtra los datos y agrupa por 'builds' manteniendo la estructura deseada."""
    result = {}
    
    for row in rows:
        if not ('PERF' in row['env_rlm_resultado'] or 'PROD' in row['env_rlm_resultado']):
            continue
        
        build = row['build']
        env_value = row['env_rlm_resultado']
        rlm_id = row['rlm_id_resultado']
        
        env_match = re.match(r'^(GT\d|SW\d)', env_value)
        if env_match:
            env_column = env_match.group(0)
        else:
            continue
        
        type_value = 'DMS' if 'DMS' in env_value else 'ECS'
        env = 'PERF' if 'PERF' in env_value else 'PROD'
        
        if build not in result:
            result[build] = {
                'Jenkins Build Label': build,
                'Type': type_value,
                'Env': env,
                'GT1': '', 'SW1': '', 'GT3': '', 'SW3': ''
            }
        
        result[build][env_column] = rlm_id
    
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
    file_path = "builds.csv"
    rows = load_csv(file_path)
    processed_data = filter_and_group_data(rows)
    save_to_csv(processed_data, CHG)
