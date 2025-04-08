import os
import re

# Patrones de anotaciones
regex_mapping_class = re.compile(r'@RequestMapping\s*\(\s*(value|path)?\s*=?\s*["\']([^"\']+)["\']')
regex_method_mapping = {
    'GET': re.compile(r'@GetMapping\s*\(\s*(value|path)?\s*=?\s*["\']([^"\']+)["\']'),
    'POST': re.compile(r'@PostMapping\s*\(\s*(value|path)?\s*=?\s*["\']([^"\']+)["\']'),
    'PUT': re.compile(r'@PutMapping\s*\(\s*(value|path)?\s*=?\s*["\']([^"\']+)["\']'),
    'DELETE': re.compile(r'@DeleteMapping\s*\(\s*(value|path)?\s*=?\s*["\']([^"\']+)["\']'),
    'PATCH': re.compile(r'@PatchMapping\s*\(\s*(value|path)?\s*=?\s*["\']([^"\']+)["\']'),
    'REQUEST': re.compile(r'@RequestMapping\s*\(([^)]*)\)')  # Necesitamos parsear los atributos
}

def limpiar_ruta(ruta):
    return ruta if ruta.startswith("/") else "/" + ruta

def parsear_request_mapping(texto):
    # Buscar value, path y method
    ruta = ""
    metodo = "GET"  # default si no se especifica
    path_match = re.search(r'(value|path)\s*=\s*["\']([^"\']+)["\']', texto)
    if path_match:
        ruta = path_match.group(2)

    metodo_match = re.search(r'method\s*=\s*RequestMethod\.([A-Z]+)', texto)
    if metodo_match:
        metodo = metodo_match.group(1)

    return metodo, ruta

def buscar_endpoints(base_path):
    endpoints = []
    for root, _, files in os.walk(base_path):
        for file in files:
            if file.endswith(".java"):
                with open(os.path.join(root, file), encoding='utf-8') as f:
                    lines = f.readlines()

                ruta_base = ""
                for i, line in enumerate(lines):
                    # Ruta base a nivel de clase
                    if "@RestController" in line or "@Controller" in line:
                        # Buscar también una línea siguiente con @RequestMapping
                        for j in range(i, min(i+5, len(lines))):
                            m = regex_mapping_class.search(lines[j])
                            if m:
                                ruta_base = limpiar_ruta(m.group(2))
                                break

                # Buscar mappings a nivel de método
                for line in lines:
                    for metodo, pattern in regex_method_mapping.items():
                        match = pattern.search(line)
                        if match:
                            if metodo == "REQUEST":
                                parsed_method, subruta = parsear_request_mapping(match.group(1))
                                endpoints.append((parsed_method, limpiar_ruta(ruta_base + subruta)))
                            else:
                                subruta = match.group(2)
                                endpoints.append((metodo, limpiar_ruta(ruta_base + subruta)))

    return endpoints

# Ruta de tu microservicio
ruta_microservicio = "./ruta/a/tu/microservicio/src/main/java"
endpoints = buscar_endpoints(ruta_microservicio)

# Imprimir resultado
print("Endpoints encontrados:")
for metodo, ruta in endpoints:
    print(f"{metodo} {ruta}")
