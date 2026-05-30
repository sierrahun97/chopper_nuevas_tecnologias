import random


def generar_simulacion_detalles(ventas_ids, productos_ids, precios_map=None, max_items=3):
    """Genera detalles de venta simulados.

    Cada detalle tiene: cantidad, precio_unitario, subtotal, venta_id, producto_id
    """
    detalles = []
    for venta_id in ventas_ids:
        n_items = random.randint(1, max_items)
        productos = random.sample(productos_ids, min(n_items, len(productos_ids)))
        for prod_id in productos:
            cantidad = random.randint(1, 5)
            if precios_map and prod_id in precios_map:
                precio = precios_map[prod_id]
            else:
                precio = round(random.uniform(5.0, 200.0), 2)
            subtotal = round(cantidad * precio, 2)

            detalle = {
                "cantidad": cantidad,
                "precio_unitario": precio,
                "subtotal": subtotal,
                "venta_id": venta_id,
                "producto_id": prod_id,
            }

            # errores controlados
            p = random.random()
            if p < 0.05:
                detalle["cantidad"] = None
            elif p < 0.10:
                detalle["subtotal"] = round(subtotal * random.uniform(0.5, 2.0), 2)
            elif p < 0.13:
                detalle["precio_unitario"] = round(precio * random.uniform(0.5, 2.0), 2)

            detalles.append(detalle)

    return detalles
