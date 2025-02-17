import os
import time
import logging
import datetime
import csv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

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
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    screenshot_path = os.path.join(SCREENSHOT_DIR, f"screenshot_{step_name}_{timestamp}.png")
    driver.save_screenshot(screenshot_path)
    logging.info(f"Captura de pantalla guardada en: {screenshot_path}")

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

        # **Buscar el CHG en el buscador**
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
        time.sleep(5)

        take_screenshot(driver, "step3_search_result")

        # **Leer el archivo CSV**
        with open(csv_filename, newline='', encoding='utf-8') as csvfile:
            csv_reader = csv.DictReader(csvfile)
            
            for index, row in enumerate(csv_reader, start=1):
                jenkins_label = row["Jenkins Build Label"]
                logging.info(f"Procesando fila {index}: {jenkins_label}")

               # Esperar hasta que el contenedor de tabs esté presente
                tabs_container = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, "tabs2_list"))
                )

                # Obtener la lista de tabs dentro del contenedor
                tabs = tabs_container.find_elements(By.CLASS_NAME, "tab_header")

                # Verificar que haya suficientes elementos en la lista
                if len(tabs) < 3:
                    logging.error("No hay suficientes tabs para seleccionar el antepenúltimo.")
                    return

                # Seleccionar el antepenúltimo elemento
                references_tab = tabs[-3]

                # Hacer scroll hasta el elemento
                driver.execute_script("arguments[0].scrollIntoView(true);", references_tab)
                time.sleep(1)  # Pequeña espera para asegurar visibilidad

                # Intentar hacer clic en la pestaña
                references_tab.click()
                logging.info("Se hizo scroll y clic en el antepenúltimo tab (References).")
                take_screenshot(driver, f"step4_references_tab_{index}")

                # 2. Click en el botón "New"
                new_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "sysverb_new"))
                )
                new_button.click()
                logging.info("Se hizo clic en el botón New")
                time.sleep(5)
                take_screenshot(driver, f"step5_new_page_loaded_{index}")

                # 3. Ingresar el valor de "Jenkins Build Label"
                input_field = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, "u_external_reference.u_id"))
                )
                input_field.send_keys(jenkins_label)
                logging.info(f"Ingresado el valor: {jenkins_label}")
                take_screenshot(driver, f"step6_enter_jenkins_label_{index}")

                # 4. Seleccionar "Enterprise Build" en el menú desplegable
                select_element = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, "u_external_reference.u_system"))
                )
                select = Select(select_element)
                select.select_by_value("Enterprise Build")
                logging.info("Seleccionada la opción Enterprise Build")
                take_screenshot(driver, f"step7_select_enterprise_build_{index}")

                # 5. Click en el botón "Submit"
                submit_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "sysverb_insert"))
                )
                submit_button.click()
                logging.info("Se hizo clic en el botón Submit")
                time.sleep(3)
                take_screenshot(driver, f"step8_submit_clicked_{index}")

                # 6. Click en el botón "Update"
                update_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "sysverb_update"))
                )
                update_button.click()
                logging.info("Se hizo clic en el botón Update")
                take_screenshot(driver, f"step9_update_clicked_{index}")

                # Esperar antes de continuar con la siguiente iteración
                time.sleep(3)

    except Exception as e:
        logging.error(f"Error durante la ejecución: {e}")

    finally:
        driver.quit()
        logging.info("Navegador cerrado.")

# Ejemplo de uso
process_chg("CHG1234", "PROD")

def scroll_to_bottom(driver):
    """Hace scroll hasta el final de la página y verifica si el scroll fue exitoso."""
    try:
        logging.info("Intentando hacer scroll hasta el final de la página...")

        # Capturar la posición inicial antes del scroll
        last_height = driver.execute_script("return document.body.scrollHeight")

        # Hacer scroll hasta el final de la página
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)  # Esperar para permitir que se carguen los elementos

        # Capturar la nueva altura de la página después del scroll
        new_height = driver.execute_script("return document.body.scrollHeight")

        if last_height == new_height:
            logging.info("El scroll no cambió la altura de la página, intentando otro método...")

            # Intento extra: forzar el scroll con desplazamiento incremental
            for _ in range(3):
                driver.execute_script("window.scrollBy(0, 500);")
                time.sleep(1)

        # Captura de pantalla después del scroll
        take_screenshot(driver, "after_scroll")
        logging.info("Scroll completado y captura de pantalla guardada.")

    except Exception as e:
        logging.error(f"Error al intentar hacer scroll: {e}")
