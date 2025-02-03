import logging 
import time
import datetime
import csv
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

# Configurar logging
logging.basicConfig(
    filename="rlm_promotion.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Configuración del WebDriver (Usando WebDriver preinstalado en Citibank)
options = webdriver.ChromeOptions()
options.add_argument("--headless")
driver = webdriver.Chrome(options=options)

# URL base del sistema RLM
rlm_base_url = "https://releaseorchestrationdeployment.citigroup.net"
rlm_login_url = f"{rlm_base_url}/brpm/users/login"

USERNAME = "fo34949"
PASSWORD = "NuevaContrasena1234!"

def take_screenshot(step_name, folder_name):
    # Obtener la fecha y hora actual para el nombre del archivo
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Crear la carpeta si no existe
    os.makedirs(folder_name, exist_ok=True)
    
    # Definir la ruta completa del archivo de la captura
    screenshot_path = os.path.join(folder_name, f"screenshot_{step_name}_{timestamp}.png")
    
    # Guardar la captura de pantalla
    driver.save_screenshot(screenshot_path)
    
    # Registrar el evento
    logging.info(f"Captura de pantalla guardada en: {screenshot_path}")

def login():
    logging.info("Iniciando sesión en RLM...")
    driver.get(rlm_login_url)
    time.sleep(3)
    driver.find_element(By.ID, "user_login").send_keys(USERNAME)
    driver.find_element(By.ID, "user_password").send_keys(PASSWORD)
    driver.find_element(By.ID, "user_password").send_keys(Keys.RETURN)
    time.sleep(5)
    logging.info("Inicio de sesión exitoso.")
    take_screenshot("login_success")

def promote_build(build, lista_ambientes):
    logging.info(f"Procesando build: {build}")
    search_box = driver.find_element(By.ID, "q")
    search_box.clear()
    search_box.send_keys(build)
    search_box.send_keys(Keys.RETURN)
    time.sleep(5)  # Asegurar que la tabla cargue completamente
    take_screenshot("after_search")

    rows = driver.find_elements(By.XPATH, "//table[contains(@class,'formatted_table')]/tbody/tr")
    logging.info(f"Se encontraron {len(rows)} filas en la tabla de builds.")
    take_screenshot("table_detected")

    selected_build_id = None

    for row in rows:
        try:
            status_element = row.find_element(By.XPATH, ".//td[@class='status']//div[contains(@class, 'state')]")
            status = status_element.text.strip()
            logging.debug(f"Texto detectado en status: '{status}'")
            
            env_element = row.find_element(By.XPATH, ".//td[contains(@title, 'DEV')]")
            env = env_element.get_attribute("title").strip()
            logging.debug(f"Texto detectado en env: '{env}'")
            
            if status in ["Started", "Hold"] and env.endswith(("DEV1", "DEV2", "DEV3")):
                selected_build_id = row.find_element(By.XPATH, "./td[@class='request_number']").text
                logging.info(f"Seleccionando build con ID: {selected_build_id}")
                break
        except Exception as e:
            logging.error(f"Error al procesar fila: {e}")

    if not selected_build_id:
        logging.error(f"No se encontró un build en estado 'Started' o 'Hold' para {build}.")
        take_screenshot("build_not_found")
        return

    # Construir y navegar a la URL del build seleccionado
    build_url = f"{rlm_base_url}/brpm/requests/{selected_build_id}"
    driver.get(build_url)
    time.sleep(3)

    logging.info("Build en estado Hold.")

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
        time.sleep(3)
    except Exception as e:
        logging.error(f"No se pudo encontrar el botón Edit del penúltimo step: {e}")

    # Ir a la pestaña Automation y seleccionar ambientes
    try:
        automation_tab = driver.find_element(By.ID, "st_automation")
        automation_tab.click()
        time.sleep(4)
    except Exception as e:
        logging.error(f"No se pudo hacer clic en la pestaña Automation: {e}")
    
    edit_buttons = driver.find_elements(By.CLASS_NAME, "edit_data_retriever_value")
    if len(edit_buttons) > 1:
        edit_buttons[1].click()  # Hacer clic en el segundo botón
        time.sleep(4)
    
    select_element = driver.find_element(By.ID, "script_argument_10241")
    options = select_element.find_elements(By.TAG_NAME, "option")
    
    # Determinar si es DMS o ECS
    is_dms = ".cfg." in build
    selected_envs = []
    values = []

    for ambiente in lista_ambientes:
        if ambiente == "PERF":
            values.extend(["GT1ECSPERF", "SW1ECSPERF", "GT3ECSPERF", "SW3ECSPERF"] if not is_dms else ["GT1DMSPERF", "SW1DMSPERF", "GT3DMSPERF", "SW3DMSPERF"])
        elif ambiente == "UAT2":
            values.append("SW1DMS" + ambiente if is_dms else "SW1ECS" + ambiente)
        elif ambiente in ["UAT1", "UAT3"]:
            values.append("GT1DMS" + ambiente if is_dms else "GT1ECS" + ambiente)
    
    logging.info(f"Valores de los ambientes a seleccionar: {values}")
    
    for option in options:
        for env in values:
            if env in option.text:
                logging.info(f"Seleccionando: {option.text}")
                if option.is_selected()==False:
                    option.click()
                selected_envs.append(option.text)

    logging.info(f"Ambientes seleccionados: {', '.join(selected_envs)}")
    take_screenshot("after_automation")

    #take_screenshot("selected_envs")
    driver.find_element(By.ID, "save_data_retriever").click()
    time.sleep(4)
    take_screenshot("save_selected_envs")
    driver.find_element(By.XPATH, "//input[@type='button' and @value='Save Step']").click() 
    take_screenshot("save_step")
    time.sleep(4)
    take_screenshot("save_step2")

    #Ejecutando start de rlm id
    start_url = f"{rlm_base_url}/brpm/requests/{selected_build_id}/update_state/start"
    driver.get(start_url)
    time.sleep(3)
    logging.info("Build en estado START.")
    #take_screenshot("start_status")

        
    #Hacer click en boton verde "complete" (comentado)
    #driver.find_element(By.XPATH, "//input[@alt='Complete' and @name='complete' and @title='Complete']").click()

    logging.info("Ambientes seleccionados: {', '.join(selected_envs)}")
    take_screenshot("after_automation")
login()

builds_envs={"jenkins-170182.dgl.sct.o.passwordlogin.dgfg.master.int-1173":["UAT1", "UAT2", "PERF"],
             "jenkins-170182.dgl.sct.o.passwordlogin.dgfg.master.int-1173":["UAT3","PERF"]
             }

for key, value in builds_envs.items():
    promote_build(key, value)

#promote_build("jenkins-170182.dgl.sct.o.passwordlogin.dgfg.master.int-1173", ["UAT3", "PERF"])


