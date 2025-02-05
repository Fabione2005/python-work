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

def obtenerVariable_input(rlm_id_base):
    """Obtiene el valor de variable_input desde la web usando Selenium."""
    
    rlm_id_url = f"{rlm_base_url}/brpm/requests/{rlm_id_base}"
    driver.get(rlm_id_url)
    time.sleep(3)

    # Obtener el penúltimo paso de la tabla
    try:
        steps_table = driver.find_element(By.ID, "steps_list")
        step_rows = steps_table.find_elements(By.TAG_NAME, "tr")
        
        if len(step_rows) < 3:
            raise Exception("No hay suficientes pasos en la tabla para identificar el penúltimo paso.")
        
        penultimate_step = step_rows[-3]
        edit_step_element = penultimate_step.find_element(By.XPATH, ".//a[contains(@class, 'step_editable_link')]")
        logging.info("Haciendo clic en el botón Edit del penúltimo paso.")
        edit_step_element.click()
        time.sleep(6)
    except Exception as e:
        logging.error(f"No se pudo encontrar el botón Edit del penúltimo step: {e}")

    # Ir a la pestaña Automation y seleccionar ambientes
    try:
        automation_tab = driver.find_element(By.ID, "st_automation")
        automation_tab.click()
        time.sleep(5)
    except Exception as e:
        logging.error(f"No se pudo hacer clic en la pestaña Automation: {e}")

    # Encuentra el elemento por su atributo argument_type="out-text"
    try:
        element = driver.find_element(By.CSS_SELECTOR, 'td[argument_type="out-text"]')
        text_value = element.text
        return text_value
    except Exception as e:
        logging.error(f"No se pudo encontrar el texto de salida en la pestaña Automation: {e}")
        return ""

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
    with open(CSV_FILE, mode="w", newline="") as file:
        fieldnames = ["build", "rlm_id_base", "rlm_id_resultado", "env_rlm_resultado", "deployed"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(datos)

def extraer_datos(input_text):
    """Toma el input dado y extrae `env_rlm_resultado` y `rlm_id_resultado`."""
    elementos = input_text.split(",")  # Dividir los valores separados por coma
    datos_extraidos = []
    
    for elemento in elementos:
        elemento = elemento.strip()
        if " - " in elemento:
            partes = elemento.split(" - ")
            env_rlm_resultado = partes[0].strip()
            rlm_id_resultado = partes[1].split("/")[-1]  # Extrae el ID al final de la URL
            datos_extraidos.append((env_rlm_resultado, rlm_id_resultado))
    
    return datos_extraidos

def actualizar_csv():
    """Proceso principal para actualizar el CSV con los valores obtenidos desde la web."""
    datos = leer_csv()
    
    while True:
        # Filtrar filas que necesitan actualización
        filas_pendientes = [fila for fila in datos if fila["rlm_id_resultado"] == "" and fila["env_rlm_resultado"] == ""]
        
        if not filas_pendientes:
            print("No hay más filas pendientes de actualización.")
            break  # Finaliza si no hay más registros por actualizar

        print("\nSe encontraron", len(filas_pendientes), "filas pendientes.")

        # Obtener variable_input desde la web usando Selenium
        rlm_id_base_actual = filas_pendientes[0]["rlm_id_base"]
        print(f"Obteniendo datos para rlm_id_base: {rlm_id_base_actual}")
        
        variable_input = obtenerVariable_input(rlm_id_base_actual)

        if not variable_input:
            print(f"No se pudo obtener información para {rlm_id_base_actual}, intentando con la siguiente...")
            continue  # Intentar con la siguiente fila si no se obtuvo resultado

        valores_extraidos = extraer_datos(variable_input)

        if len(valores_extraidos) != len(filas_pendientes):
            print(f"El número de valores extraídos ({len(valores_extraidos)}) no coincide con las filas pendientes ({len(filas_pendientes)}).")
            continue  # Intentar con la siguiente fila si hay un error en los datos obtenidos
        
        # Asignar valores a las filas pendientes
        for i in range(len(valores_extraidos)):
            filas_pendientes[i]["rlm_id_resultado"] = valores_extraidos[i][1]
            filas_pendientes[i]["env_rlm_resultado"] = valores_extraidos[i][0]

        # Escribir los cambios en el CSV
        escribir_csv(datos)
        print("Actualización completada con éxito.\n")

# Ejecutar la actualización del CSV
actualizar_csv()

# Cerrar el WebDriver
driver.quit()
