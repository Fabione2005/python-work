import csv
import time
import logging
import os
from selenium import webdriver
from selenium.webdriver.common.by import By

# Configuración del WebDriver
options = webdriver.ChromeOptions()
options.add_argument("--headless")  # Ejecutar en modo sin interfaz
driver = webdriver.Chrome(options=options)

# URL base del sistema RLM
rlm_base_url = "https://releaseorchestrationdeployment.citigroup.net"

# Archivo CSV
CSV_FILE = "builds.csv"

def escribirTicketInput(ticket_number):
    """Realiza la lógica de edición en la web."""
    try:
        steps_table = driver.find_element(By.ID, "steps_list")
        step_rows = steps_table.find_elements(By.TAG_NAME, "tr")

        if len(step_rows) <= 0:
            raise Exception("No hay suficientes pasos en la tabla para identificar el penúltimo paso.")

        primer_step = step_rows[0]
        edit_step_element = primer_step.find_element(By.XPATH, ".//a[contains(@class, 'step_editable_link')]")
        logging.info("Haciendo clic en el botón Edit del penúltimo paso.")
        edit_step_element.click()
        time.sleep(8)

    except Exception as e:
        logging.error(f"No se pudo encontrar el botón Edit del penúltimo step: {e}")

    try:
        automation_tab = driver.find_element(By.ID, "st_automation")
        automation_tab.click()
        time.sleep(6)

    except Exception as e:
        logging.error(f"No se pudo hacer click en la pestaña Automation: {e}")

    input_element = driver.find_element(By.ID, "script_argument_10148")
    input_element.send_keys(ticket_number)

def leer_csv():
    """Lee el archivo CSV y devuelve su contenido en forma de lista de diccionarios."""
    if not os.path.exists(CSV_FILE):
        print(f"El archivo {CSV_FILE} no existe.")
        return []
    
    with open(CSV_FILE, mode="r", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)

def escribir_csv(datos):
    """Escribe los datos modificados de vuelta al archivo CSV."""
    fieldnames = ["build", "rlm_id_base", "rlm_id_resultado", "env_rlm_resultado", "deployed", "CHG"]

    with open(CSV_FILE, mode="w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(datos)

def procesar_filas():
    """Procesa solo las filas donde deployed es 'False'."""
    datos = leer_csv()

    for fila in datos:
        if fila["deployed"].strip().lower() != "false":
            continue  # Solo procesar filas donde deployed es "False"

        rlm_id_resultado = fila["rlm_id_resultado"]
        env_rlm_resultado = fila["env_rlm_resultado"]
        ticket_number = fila["CHG"]

        if not rlm_id_resultado:
            continue  # Saltar si no hay un rlm_id_resultado

        if "PERF" in env_rlm_resultado or "PROD" in env_rlm_resultado:
            url = f"{rlm_base_url}/brpm/requests/{rlm_id_resultado}"
            driver.get(url)
            time.sleep(5)
            escribirTicketInput(ticket_number)
        else:
            url = f"{rlm_base_url}/brpm/requests/{rlm_id_resultado}/update_state/start"
            driver.get(url)
            time.sleep(5)

        # Actualizar el campo deployed a "True"
        fila["deployed"] = "True"

    escribir_csv(datos)
    print("Proceso completado.")

# Ejecutar el proceso
procesar_filas()

# Cerrar el WebDriver
driver.quit()
