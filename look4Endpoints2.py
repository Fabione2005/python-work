import os
import re

def limpiar_ruta(ruta):
    return ruta if ruta.startswith("/") else "/" + ruta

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

                    # Detectar ruta base en clase
                    if "@RequestMapping" in line and '(' in line:
                        match = re.search(r'(value|path)?\s*=\s*"([^"]+)"', line)
                        if match:
                            ruta_base = limpiar_ruta(match.group(2))

                    # Combinar líneas de anotaciones (ej: @PostMapping(... \n ...))
                    if line.startswith("@PostMapping") or line.startswith("@GetMapping") or \
                       line.startswith("@PutMapping") or line.startswith("@DeleteMapping") or \
                       line.startswith("@PatchMapping") or line.startswith("@RequestMapping"):
                        dentro_de_anotacion = True
                        anotacion_acumulada = line
                        if ")" in line:
                            dentro_de_anotacion = False
                            metodo, ruta = procesar_anotacion(anotacion_acumulada)
                            if ruta:
                                endpoints.append((metodo, limpiar_ruta(ruta_base + ruta)))
                            anotacion_acumulada = ""
                    elif dentro_de_anotacion:
                        anotacion_acumulada += line
                        if ")" in line:
                            dentro_de_anotacion = False
                            metodo, ruta = procesar_anotacion(anotacion_acumulada)
                            if ruta:
                                endpoints.append((metodo, limpiar_ruta(ruta_base + ruta)))
                            anotacion_acumulada = ""
    return endpoints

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

    ruta_match = re.search(r'value\s*=\s*"([^"]+)"', anotacion)
    if ruta_match:
        ruta = ruta_match.group(1)

    return metodo, ruta

# Usa una ruta válida en tu sistema
ruta_microservicio = r"C:\Users\F034949\IdeaProjects\LoginAuth\dgl-sct-o-fuip"
endpoints = buscar_endpoints(ruta_microservicio)

print("Endpoints encontrados:")
for metodo, ruta in endpoints:
    print(f"{metodo} {ruta}")
