import os
import re

def limpiar_ruta(ruta):
    return ruta if ruta.startswith("/") else "/" + ruta

def procesar_anotacion(anotacion):
    ruta = ""
    metodo = "GET"  # default
    if anotacion.startswith("@GetMapping"):
        metodo = "GET"
    elif anotacion.startswith("@PostMapping"):
        metodo = "POST"
    elif anotacion.startswith("@PutMapping"):
        metodo = "PUT"
    elif anotacion.startswith("@DeleteMapping"):
        metodo = "DELETE"
    elif anotacion.startswith("@PatchMapping"):
        metodo = "PATCH"
    elif anotacion.startswith("@RequestMapping"):
        metodo_match = re.search(r'method\s*=\s*RequestMethod\.([A-Z]+)', anotacion)
        if metodo_match:
            metodo = metodo_match.group(1)

    ruta_match = re.search(r'(value|path)?\s*=\s*"([^"]+)"', anotacion)
    if ruta_match:
        ruta = ruta_match.group(2)

    return metodo, ruta

def buscar_endpoints(base_path):
    endpoints = []
    for root, _, files in os.walk(base_path):
        for file in files:
            if file.endswith(".java"):
                with open(os.path.join(root, file), encoding='utf-8') as f:
                    lines = f.readlines()

                ruta_base = ""
                dentro_clase_mapping = False
                acumulado_clase = ""

                dentro_de_anotacion = False
                anotacion_acumulada = ""

                for i, line in enumerate(lines):
                    line = line.strip()

                    # --- Detectar @RequestMapping de clase (posiblemente multilínea) ---
                    if line.startswith("@RequestMapping") and "(" in line:
                        dentro_clase_mapping = True
                        acumulado_clase = line
                        if ")" in line:
                            dentro_clase_mapping = False
                            ruta_base = extraer_ruta_base(acumulado_clase)
                    elif dentro_clase_mapping:
                        acumulado_clase += line
                        if ")" in line:
                            dentro_clase_mapping = False
                            ruta_base = extraer_ruta_base(acumulado_clase)

                    # --- Detectar anotaciones de métodos ---
                    if any(line.startswith(a) for a in ["@PostMapping", "@GetMapping", "@PutMapping", "@DeleteMapping", "@PatchMapping", "@RequestMapping"]):
                        dentro_de_anotacion = True
                        anotacion_acumulada = line
                        if ")" in line:
                            dentro_de_anotacion = False
                            metodo, ruta = procesar_anotacion(anotacion_acumulada)
                            if not ruta_base and not ruta:
                                continue  # evita mostrar GET /
                            ruta_completa = limpiar_ruta(ruta_base + ruta) if ruta else limpiar_ruta(ruta_base)
                            endpoints.append((metodo, ruta_completa))
                            anotacion_acumulada = ""
                    elif dentro_de_anotacion:
                        anotacion_acumulada += line
                        if ")" in line:
                            dentro_de_anotacion = False
                            metodo, ruta = procesar_anotacion(anotacion_acumulada)
                            if not ruta_base and not ruta:
                                continue
                            ruta_completa = limpiar_ruta(ruta_base + ruta) if ruta else limpiar_ruta(ruta_base)
                            endpoints.append((metodo, ruta_completa))
                            anotacion_acumulada = ""

    return endpoints

def extraer_ruta_base(texto):
    match = re.search(r'(value|path)?\s*=\s*"([^"]+)"', texto)
    if match:
        return limpiar_ruta(match.group(2))
    return ""

# Usa la ruta válida de tu microservicio
ruta_microservicio = r"C:\Users\F034949\IdeaProjects\LoginAuth\dgl-sct-o-fuip"
endpoints = buscar_endpoints(ruta_microservicio)

print("Endpoints encontrados:")
for metodo, ruta in endpoints:
    print(f"{metodo} {ruta}")
