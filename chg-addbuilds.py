import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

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
        time.sleep(3)  # Esperar para asegurar carga de la página

        # Captura de pantalla después de cargar la página
        driver.save_screenshot("step1_loaded_page.png")
        logging.info("Página cargada, captura de pantalla guardada como 'step1_loaded_page.png'.")

        # Encontrar el campo de búsqueda e ingresar 'CHG'
        search_input = driver.find_element(By.ID, "sysparm_search")
        search_input.send_keys(chg_value)
        logging.info(f"Texto '{chg_value}' ingresado en el campo de búsqueda.")

        # Captura de pantalla después de ingresar el texto
        driver.save_screenshot("step2_text_entered.png")
        logging.info("Captura de pantalla guardada como 'step2_text_entered.png'.")

        # Presionar "Enter" o hacer clic en la lupa
        search_input.send_keys(Keys.RETURN)  # Alternativamente, podrías hacer clic en la lupa
        
        logging.info("Enter presionado en el buscador.")

        # Esperar a que cargue la página de resultados
        time.sleep(5)

        # Captura de pantalla después de la búsqueda
        driver.save_screenshot("step3_search_result.png")
        logging.info("Captura de pantalla guardada como 'step3_search_result.png'.")

    except Exception as e:
        logging.error(f"Error durante la ejecución: {e}")

    finally:
        #driver.quit()
        logging.info("Navegador cerrado.")

# Ejemplo de uso
search_chg("CHG")
