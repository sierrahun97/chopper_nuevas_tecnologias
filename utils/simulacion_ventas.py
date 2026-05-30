import random
from datetime import datetime, timedelta
import uuid


def generar_simulacion_ventas(n_ventas, cliente_ids=None):
    """Genera ventas simuladas.

    Cada venta tiene: codigo_venta, fecha, total, cliente_id
    """
    ventas = []
    fecha_inicio = datetime(2025, 1, 1)
    for _ in range(n_ventas):
        codigo = f"VTA-{uuid.uuid4().hex[:8].upper()}"
        fecha = fecha_inicio + timedelta(days=random.randint(0, 365))
        cliente_id = random.choice(cliente_ids) if cliente_ids else random.randint(1, 20)
        total = random.randrange(20000, 2000001, 500)

        venta = {
            "codigo_venta": codigo,
            "fecha": fecha,
            "total": total,
            "cliente_id": cliente_id,
        }

        # errores controlados
        p = random.random()
        if p < 0.07:
            venta["fecha"] = fecha.strftime("%d/%m/%Y")
        elif p < 0.12:
            venta["total"] = None
        elif p < 0.17:
            venta["cliente_id"] = None

        ventas.append(venta)

    return ventas
