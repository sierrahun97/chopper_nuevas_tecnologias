import requests


def consumir_tabla_detalleventa():

    # 1. Almacenar la URL+EP en una variable
    url = "http://localhost:8080/detalle-venta/traer"

    try:
        # 2. Activar el requests
        respuesta = requests.get(url, timeout=5)
        # 3. Verificar el status
        respuesta.raise_for_status()
        # 4. Verificar el formato de respuesta
        datos = respuesta.json()
        return datos
    except requests.exceptions.RequestException as e:
        print(f"Warning: no se pudo obtener detalle-venta desde {url}: {e}")
        return []
