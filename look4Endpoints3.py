import os
import re

def limpiar_ruta(ruta):
    ruta = ruta.strip()
    if not ruta.startswith("/"):
        ruta = "/" + ruta
    return ruta.rstrip("/")

def procesar_anotacion(anotacion):
    ruta = ""
    metodo = "GET"  # por defecto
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

    ruta_match = re.search(r'value\s*=\s*"([^"]+)"', anotacion)
    if ruta_match:
        ruta = ruta_match.group(1)

    return metodo, limpiar_ruta(ruta) if ruta else ""

def buscar_endpoints(base_path):
    endpoints = []
    for root, _, files in os.walk(base_path):
        for file in files:
            if file.endswith(".java"):
                with open(os.path.join(root, file), encoding='utf-8') as f:
                    lines = f.readlines()

                ruta_base = ""
                dentro_de_anotacion = False
                anotacion_acumulada = ""

                for i, line in enumerate(lines):
                    line = line.strip()

                    # Buscar @RequestMapping a nivel de clase
                    if "@RequestMapping" in line and "(" in line:
                        clase_match = re.search(r'value\s*=\s*"([^"]+)"', line)
                        if clase_match:
                            ruta_base = limpiar_ruta(clase_match.group(1))
                        else:
                            # si está en varias líneas, buscar las siguientes
                            j = i
                            while j < len(lines) and ")" not in lines[j]:
                                if 'value' in lines[j] or 'path' in lines[j]:
                                    clase_match = re.search(r'(value|path)\s*=\s*"([^"]+)"', lines[j])
                                    if clase_match:
                                        ruta_base = limpiar_ruta(clase_match.group(2))
                                        break
                                j += 1

                    # Detectar inicio de anotación de método
                    if any(line.startswith(a) for a in ["@PostMapping", "@GetMapping", "@PutMapping", "@DeleteMapping", "@PatchMapping", "@RequestMapping"]):
                        dentro_de_anotacion = True
                        anotacion_acumulada = line
                        if ")" in line:
                            dentro_de_anotacion = False
                            metodo, subruta = procesar_anotacion(anotacion_acumulada)
                            endpoints.append((metodo, limpiar_ruta(ruta_base + subruta)))
                    elif dentro_de_anotacion:
                        anotacion_acumulada += line
                        if ")" in line:
                            dentro_de_anotacion = False
                            metodo, subruta = procesar_anotacion(anotacion_acumulada)
                            endpoints.append((metodo, limpiar_ruta(ruta_base + subruta)))
                            anotacion_acumulada = ""
    return endpoints

# Reemplaza esta ruta por la correcta en tu sistema
ruta_microservicio = r"C:\Users\F034949\IdeaProjects\LoginAuth\dgl-sct-o-fuip"
endpoints = buscar_endpoints(ruta_microservicio)

print("Endpoints encontrados:")
for metodo, ruta in endpoints:
    print(f"{metodo} {ruta}")
