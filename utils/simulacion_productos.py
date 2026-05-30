import random

NOMBRES_BASE = [
    "Concentrado Premium Perro Adulto",
    "Concentrado Cachorro",
    "Concentrado Gato Adulto",
    "Snacks Naturales Perro",
    "Comida Húmeda Gato",
    "Vitaminas Caninas",
    "Antiparasitario Externo",
    "Champú Hipoalergénico",
    "Collar Antipulgas",
    "Cama Ortopédica Mascotas",
    "Arena para Gatos",
    "Bebedero Automático",
    "Juguete Interactivo",
    "Correa Retráctil",
    "Transportador Plegable",
]
CATEGORIAS = ["ALIMENTOS", "SNACKS", "MEDICAMENTOS", "ACCESORIOS", "HIGIENE"]


def generar_simulacion_productos(n):
    """Genera una lista de productos simulados.

    Cada elemento tiene: codigo_producto, nombre_producto, precio, categoria_producto,
    descripcion_producto, stock, descuento_vip, url
    """
    productos = []
    usados = set()
    for i in range(n):
        base = random.choice(NOMBRES_BASE)
        suf = f"{random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}{random.randint(10,99)}"
        nombre = f"{base} {suf}"
        while nombre in usados:
            suf = f"{random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}{random.randint(10,99)}"
            nombre = f"{base} {suf}"
        usados.add(nombre)

        # Precios en COP (pesos colombianos)
        precio = random.randrange(8000, 450001, 500)
        stock = random.randint(0, 100)
        descuento = round(random.uniform(0.05, 0.20), 2)
        codigo = f"PROD{str(1000 + i).zfill(4)}"
        url = f"http://chopper.com/productos/{suf.lower()}"
        descripcion = f"Producto {suf} de ejemplo"

        producto = {
            "codigo_producto": codigo,
            "nombre_producto": nombre,
            "precio": precio,
            "categoria_producto": random.choice(CATEGORIAS),
            "descripcion_producto": descripcion,
            "stock": stock,
            "descuento_vip": descuento,
            "url": url,
        }

        # errores controlados
        p = random.random()
        if p < 0.05:
            producto["descripcion_producto"] = None
        elif p < 0.10:
            producto["precio"] = -abs(precio)
        elif p < 0.15:
            producto["stock"] = stock * 1000
        elif p < 0.20:
            producto["url"] = url.replace("http://", "")
        elif p < 0.25:
            producto["nombre_producto"] = producto["nombre_producto"].upper()

        productos.append(producto)

    return productos
