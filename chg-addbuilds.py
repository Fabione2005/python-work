import os
import time
import logging
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

# Definir carpeta base para logs y capturas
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

def search_chg(chg_value):
    logging.info("Iniciando navegador en modo headless...")

    # Configuración del navegador en modo headless
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=chrome_options)

    try:
        # Navegar a la URL
        url = "https://servicemanagement.citigroup.net/navpage.do"
        logging.info(f"Navegando a {url}...")
        driver.get(url)
        time.sleep(3)

        take_screenshot(driver, "step1_loaded_page")
        logging.info("Página cargada correctamente.")

        # Encontrar el campo de búsqueda e ingresar 'CHG'
        search_input = driver.find_element(By.ID, "sysparm_search")
        search_input.send_keys(chg_value)
        logging.info(f"Texto '{chg_value}' ingresado en el campo de búsqueda.")

        take_screenshot(driver, "step2_text_entered")

        # Presionar "Enter"
        search_input.send_keys(Keys.RETURN)
        logging.info("Enter presionado en el buscador.")

        # Esperar a que cargue la página de resultados
        time.sleep(5)

        take_screenshot(driver, "step3_search_result")

    except Exception as e:
        logging.error(f"Error durante la ejecución: {e}")

    finally:
        driver.quit()
        logging.info("Navegador cerrado.")

# Ejemplo de uso
search_chg("CHG")
