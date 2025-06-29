import os
import time
import logging
import datetime
import csv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from utils import *

# Definir carpetas para logs y capturas de pantalla
BASE_DIR = "chg-addbuilds"
LOG_DIR = os.path.join(BASE_DIR, "logs")
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")

# Crear carpetas si no existen
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# Configurar logging
log_file_path = os.path.join(LOG_DIR, "chg_script.log")
logging.basicConfig(
    filename=log_file_path,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def take_screenshot(driver, step_name):
    """Captura una pantalla y la guarda en la carpeta de screenshots."""
    # timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    # screenshot_path = os.path.join(SCREENSHOT_DIR, f"screenshot_{step_name}_{timestamp}.png")
    # driver.save_screenshot(screenshot_path)
    # logging.info(f"Captura de pantalla guardada en: {screenshot_path}")
    pass

def scroll_inside_iframe(driver):
    """Cambia al iframe y hace scroll dentro del contenedor usando JavaScript."""
    try:
        logging.info("Intentando cambiar al iframe y hacer scroll...")

        # Esperar hasta que el área de scroll esté disponible
        scroll_area = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "change_request.form_scroll"))
        )
        logging.info("Área de scroll encontrada dentro del iframe.")

        # Aplicar scroll dentro del área con JavaScript
        driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight;", scroll_area)
        time.sleep(1)  # Pequeña espera para asegurar que el scroll se realice

        # Captura de pantalla después del scroll
        take_screenshot(driver, "after_js_scroll")
        logging.info("Scroll con JavaScript completado dentro del iframe.")

    except Exception as e:
        logging.error(f"Error al intentar hacer scroll con JavaScript dentro del iframe: {e}")

def add_data(data, type, index, driver):
    # Hacer scroll hasta el elemento
    scroll_inside_iframe(driver)
    logging.info("Hacer scroll hasta el elemento, completado")

    references_tab = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.XPATH, "//span[contains(@class, 'tab_caption_text') and contains(text(), 'References')]"))
    )

    # Asegurar que el elemento sea visible antes de hacer clic
    WebDriverWait(driver, 5).until(EC.element_to_be_clickable(references_tab))

    # Hacer clic en la pestaña
    references_tab.click()
    logging.info("Se hizo clic en la pestaña References.")

    # Tomar captura de pantalla
    take_screenshot(driver, "step4_references_tab_clicked")

    # 2. Click en el botón "New"
    references_tab_content = driver.find_element(By.XPATH, "//div[@data-tab-caption='References']")
    new_button = references_tab_content.find_element(By.ID, "sysverb_new")

    new_button.click()
    logging.info("Se hizo clic en el botón New")
    time.sleep(5)
    take_screenshot(driver, f"step5_new_page_loaded_{index}")

    # 3. Ingresar el valor de "Jenkins Build Label"
    input_field = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.ID, "u_external_reference.u_id"))
    )
    input_field.send_keys(data)
    logging.info(f"Ingresado el valor: {data}")
    take_screenshot(driver, f"step6_enter_jenkins_label_{index}")

    # 4. Seleccionar "Enterprise Build" o "RLM" en el menú desplegable
    select_element = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.ID, "u_external_reference.u_system"))
    )
    select = Select(select_element)
    select.select_by_value(type)
    logging.info(f"Seleccionada la opción {type}")
    take_screenshot(driver, f"step7_select_enterprise_build_{index}")

    # 5. Click en el botón "Submit"
    submit_button = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.ID, "sysverb_insert"))
    )
    submit_button.click()
    logging.info("Se hizo clic en el botón Submit")
    time.sleep(2)
    take_screenshot(driver, f"step8_submit_clicked_{index}")

    # 6. Click en el botón "Update"
    update_button = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.ID, "sysverb_update"))
    )
    update_button.click()
    logging.info("Se hizo clic en el botón Update")
    take_screenshot(driver, f"step9_update_clicked_{index}")

    # Esperar antes de continuar con la siguiente iteración
    time.sleep(2)

def process_chg(chg_value, env_value):
    csv_filename = f"info-{chg_value}-{env_value}.csv"

    # Verificar si el archivo CSV existe
    if not os.path.exists(csv_filename):
        logging.error(f"El archivo {csv_filename} no existe.")
        return

    logging.info(f"Leyendo el archivo CSV: {csv_filename}")

    # Configurar navegador en modo headless
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=chrome_options)

    try:
        # Navegar a la URL principal
        url = "https://servicemanagement.citigroup.net/navpage.do"
        logging.info(f"Navegando a {url}...")
        driver.get(url)
        time.sleep(3)

        take_screenshot(driver, "step1_loaded_page")

        # Buscar el CHG en el buscador
        search_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "sysparm_search"))
        )

        search_input.send_keys(chg_value)
        logging.info(f"Ingresado CHG: {chg_value}")
        take_screenshot(driver, "step2_chg_entered")

        # Presionar "Enter" en el buscador
        search_input.send_keys(Keys.RETURN)
        logging.info("Enter presionado en el buscador.")

        # Esperar a que cargue la página de resultados
        time.sleep(3)
        take_screenshot(driver, "step3_search_result")
        logging.info("Intentando cambiar al iframe y hacer scroll...")

        # Esperar hasta que el iframe esté presente y cambiar a él
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, "gsft_main")))
        driver.switch_to.frame("gsft_main")
        logging.info("Cambiado al iframe correctamente.")

        # Leer el archivo CSV
        with open(csv_filename, newline='', encoding='utf-8') as csvfile:
            csv_reader = csv.DictReader(csvfile)

            for index, row in enumerate(csv_reader, start=1):
                jenkins_label = row["Jenkins Build Label"]
                logging.info(f"Procesando fila {index}: {jenkins_label}")
                add_data(jenkins_label, "Enterprise Build", index, driver)

                gt1 = row["GT1"]
                sw1 = row["SW1"]
                gt3 = row["GT3"]
                sw3 = row["SW3"]

                filtered_values = ""

                if env_value == "PROD":
                    logging.info("Variable env_value es PROD")
                    filtered_values = [str(value) for value in [sw1, sw3, gt1, gt3] if value]
                    logging.info(f"Valor de la variable filtered_values 1 {filtered_values}")
                else:
                    logging.info("Variable env_value es PERF")
                    filtered_values = [str(value) for value in [gt1, sw1, gt3, sw3] if value]
                    logging.info(f"Valor de la variable filtered_values 2 {filtered_values}")

                logging.info(f"Valor de la variable filtered_values 3 {filtered_values}")

                if not filtered_values:
                    logging.info("Build sin rlm ids")
                else:
                    concatenated_values = "_".join(filtered_values)
                    logging.info(f"Procesando fila {index}: {concatenated_values}")
                    add_data(concatenated_values, "RLM", index, driver)

    except Exception as e:
        logging.error(f"Error durante la ejecución: {e}")

    finally:
        driver.quit()
        logging.info("Navegador cerrado.")

# Ejemplo de uso
process_chg("CHG0008799572", "PROD")
