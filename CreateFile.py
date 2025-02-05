import os
import logging 
import time
import datetime
import csv

CSV_FILE = "builds.csv"

def crear_archivo_csv():
    """Crea el archivo CSV si no existe y escribe la cabecera."""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode="w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["build", "rlm_id_base", "rlm_id_resultado", "env_rlm_resultado", "deployed"])
        logging.info(f"Archivo CSV creado: {CSV_FILE}")

def agregar_fila_csv(build, rlm_id_base):
    """Agrega una fila con build, rlm_id_base, rlm_id_resultado, env_rlm_resultado y deployed al archivo CSV."""
    with open(CSV_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([build, rlm_id_base, "", "", False])  # rlm_id_resultado y env_rlm_resultado vacíos, deployed en False
    logging.info(f"Registro agregado al CSV: {build}, {rlm_id_base}, deployed=False")

crear_archivo_csv()
# Guardar en el CSV
agregar_fila_csv("jenkins-170182.dgl.sct.o.passwordlogin.dgfg.master.int-1173", "10550469")
agregar_fila_csv("jenkins-170182.dgl.sct.o.passwordlogin.dgfg.master.int-1173", "10550469")
agregar_fila_csv("jenkins-170182.dgl.sct.o.passwordlogin.dgfg.master.int-1173", "10550469")
