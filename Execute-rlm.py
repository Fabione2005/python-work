import csv
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def get_driver():
    """Configura y devuelve una instancia de WebDriver."""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # Ejecutar en modo sin interfaz gráfica
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

def process_csv(file_path, env_rlm_resultado):
    """Lee el CSV, navega a la URL correspondiente y actualiza la columna 'deployed' a True."""
    driver = get_driver()
    
    rows = []
    with open(file_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        fieldnames = reader.fieldnames
        
        for row in reader:
            rlm_id_resultado = row.get("rlm_id_resultado")
            if not rlm_id_resultado:
                continue
            
            if env_rlm_resultado and any(env_rlm_resultado.upper() in val for val in ["PERF", "PROD"]):
                url = f"https://releaseorchestrationdeployment.citigroup.net/brpm/requests/{rlm_id_resultado}"
            else:
                url = f"https://releaseorchestrationdeployment.citigroup.net/brpm/requests/{rlm_id_resultado}/update_state/start"
            
            print(f"Navegando a: {url}")
            driver.get(url)
            
            row["deployed"] = "True"  # Actualizar la columna 'deployed'
            rows.append(row)
    
    driver.quit()
    
    with open(file_path, "w", newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    csv_file_path = "builds.csv"  # Ruta del archivo CSV
    env_rlm_resultado = os.getenv("env_rlm_resultado", "")  # Obtener variable de entorno
    process_csv(csv_file_path, env_rlm_resultado)
