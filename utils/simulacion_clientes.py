import random
from datetime import datetime, timedelta

def generar_simulacion_clientes(n):
    nombres = ["Juan", "Luis", "Pablo", "Maria", "Valentina", "Camila"]
    roles = ["cliente", "admin"]

    clientes = []
    for _ in range(n):
        nombre = random.choice(nombres)
        email = f"{nombre.lower()}@gmail.com"
        contrasena = f"{nombre.lower()}123"
        telefono = int(f"3{random.randint(10,99)}{random.randint(100,999)}{random.randint(1000,9999)}")
        rol = random.choice(roles)
        is_vip = random.choice([True, False])

        cliente = {
            "nombre_cliente": nombre,
            "email": email,
            "contrasena": contrasena,
            "telefono": telefono,
            "rol": rol,
            "is_vip": is_vip,
        }

        # Inyectar errores controlados
        probabilidadError = random.random()
        if probabilidadError < 0.20:
            cliente["nombre_cliente"] = None
        elif probabilidadError < 0.40:
            cliente["email"] = cliente["email"].split("@")[0] + "@gmail"  # email inválido
        elif probabilidadError < 0.50:
            cliente["contrasena"] = cliente["contrasena"][:3]  # contraseña corta
        elif probabilidadError < 0.80:
            cliente["telefono"] = f" 3{random.randint(10,99)}{random.randint(100,999)}{random.randint(1000,9999)} "  # formato raro pero limpiable
        elif probabilidadError < 0.90:
            cliente["rol"] = " " + cliente["rol"].upper()  # error intencional
        elif probabilidadError < 0.95:
            cliente["is_vip"] = None

        clientes.append(cliente)

    return clientes