import os
import pandas as pd

from notebook.consumo.consumo_tabla_clientes import consumir_tabla_clientes
from notebook.consumo.consumo_tabla_productos import consumir_tabla_productos
from notebook.consumo.consumo_tabla_ventas import consumir_tabla_ventas
from notebook.consumo.consumo_tabla_detalleventa import consumir_tabla_detalleventa

from notebook.limpieza.limpieza_clientes import limpiar_cliente
from notebook.limpieza.limpieza_productos import limpiar_productos
from notebook.limpieza.limpieza_ventas import limpiar_ventas
from notebook.limpieza.limpieza_detalleventa import limpiar_detalleventa

from notebook.transformacion.transformacion_tabla_clientes import transformar_tabla_clientes
from notebook.transformacion.transformacion_tabla_productos import transformar_tabla_productos
from notebook.transformacion.transformacion_tabla_ventas import transformar_tabla_ventas
from notebook.transformacion.transformacion_tabla_detalleventa import transformar_tabla_detalleventa

from notebook.graficos.graficos_clientes import graficar_tabla_clientes
from notebook.graficos.graficos_productos import graficar_tabla_productos
from notebook.graficos.graficos_ventas import graficar_tabla_ventas
from notebook.graficos.graficos_detalleventa import graficar_tabla_detalleventa

# Simulación utils (fallback cuando los endpoints están vacíos)
from utils.simulacion_clientes import generar_simulacion_clientes
from utils.simulacion_productos import generar_simulacion_productos
from utils.simulacion_ventas import generar_simulacion_ventas
from utils.simulacion_detalleventa import generar_simulacion_detalles

# Parámetros de simulación (puedes ajustar con variables de entorno)
SIM_CLIENTES = int(os.environ.get("SIM_CLIENTES", 20))
SIM_PRODUCTOS = int(os.environ.get("SIM_PRODUCTOS", 20))
SIM_VENTAS = int(os.environ.get("SIM_VENTAS", 100))
SIM_MAX_ITEMS = int(os.environ.get("SIM_MAX_ITEMS", 4))


def ensure_ids(records, id_key, start=1):
	"""Asegura que cada dict en records tenga un id único en id_key."""
	if not isinstance(records, list):
		return
	existing = [r.get(id_key) for r in records if r.get(id_key) is not None]
	try:
		existing = [int(x) for x in existing]
	except Exception:
		existing = []
	next_id = max(existing) + 1 if existing else start
	for r in records:
		if r.get(id_key) is None:
			r[id_key] = next_id
			next_id += 1


# ── Clientes ───────────────────────────────────────────────────────────────────
datos_tabla_clientes = consumir_tabla_clientes()
if not datos_tabla_clientes:
	print(f"No se obtuvo clientes desde API — generando {SIM_CLIENTES} simulados desde utils")
	datos_tabla_clientes = generar_simulacion_clientes(SIM_CLIENTES)

ensure_ids(datos_tabla_clientes, "id_cliente")
data_frame_clientes = pd.DataFrame(datos_tabla_clientes)
data_frame_limpio_clientes = limpiar_cliente(data_frame_clientes)

# Si la limpieza deja pocos clientes, intentar generar más simulados para completar
if len(data_frame_limpio_clientes) < SIM_CLIENTES:
	attempts = 0
	while len(data_frame_limpio_clientes) < SIM_CLIENTES and attempts < 3:
		need = SIM_CLIENTES - len(data_frame_limpio_clientes)
		print(f"Generando {need} clientes simulados adicionales (intento {attempts+1})")
		nuevos = generar_simulacion_clientes(need)
		datos_tabla_clientes.extend(nuevos)
		ensure_ids(datos_tabla_clientes, "id_cliente")
		data_frame_clientes = pd.DataFrame(datos_tabla_clientes)
		data_frame_limpio_clientes = limpiar_cliente(data_frame_clientes)
		attempts += 1
	if len(data_frame_limpio_clientes) < SIM_CLIENTES:
		print(f"Warning: solo se obtuvieron {len(data_frame_limpio_clientes)} clientes limpios tras intentos de simulación")

# Las transformaciones y gráficos de clientes se generan después de procesar ventas
# (necesitamos las ventas para métricas por cliente como RFM y top clientes)


# ── Productos ──────────────────────────────────────────────────────────────────
datos_tabla_productos = consumir_tabla_productos()
if not datos_tabla_productos:
	print(f"No se obtuvo productos desde API — generando {SIM_PRODUCTOS} simulados desde utils")
	datos_tabla_productos = generar_simulacion_productos(SIM_PRODUCTOS)

ensure_ids(datos_tabla_productos, "id_producto")
data_frame_productos = pd.DataFrame(datos_tabla_productos)
data_frame_limpio_productos = limpiar_productos(data_frame_productos)

# Si la limpieza deja pocos productos, intentar generar más simulados para completar
if len(data_frame_limpio_productos) < SIM_PRODUCTOS:
	attempts = 0
	while len(data_frame_limpio_productos) < SIM_PRODUCTOS and attempts < 3:
		need = SIM_PRODUCTOS - len(data_frame_limpio_productos)
		print(f"Generando {need} productos simulados adicionales (intento {attempts+1})")
		nuevos = generar_simulacion_productos(need)
		datos_tabla_productos.extend(nuevos)
		ensure_ids(datos_tabla_productos, "id_producto")
		data_frame_productos = pd.DataFrame(datos_tabla_productos)
		data_frame_limpio_productos = limpiar_productos(data_frame_productos)
		attempts += 1
	if len(data_frame_limpio_productos) < SIM_PRODUCTOS:
		print(f"Warning: solo se obtuvieron {len(data_frame_limpio_productos)} productos limpios tras intentos de simulación")

agrupaciones_productos = transformar_tabla_productos(data_frame_limpio_productos)


# ── Ventas ─────────────────────────────────────────────────────────────────────
# Intentar mapear ventas anidadas en los clientes a su cliente correspondiente
venta_to_cliente = {}
for c in datos_tabla_clientes:
	cliente_id = c.get("id_cliente") or c.get("id")
	for v in c.get("ventas") or []:
		vid = v.get("id_venta") or v.get("id") or v.get("venta_id") or v.get("codigo_venta")
		if vid is not None:
			venta_to_cliente[str(vid)] = cliente_id

datos_tabla_ventas = consumir_tabla_ventas()
if isinstance(datos_tabla_ventas, list):
	for v in datos_tabla_ventas:
		if ("cliente_id" not in v or v.get("cliente_id") is None):
			vid = v.get("id_venta") or v.get("id") or v.get("venta_id") or v.get("codigo_venta")
			if vid is not None and str(vid) in venta_to_cliente:
				v["cliente_id"] = venta_to_cliente.get(str(vid))
if not datos_tabla_ventas:
	# usar los id_cliente generados/obtenidos para crear ventas simuladas
	cliente_ids = [c.get("id_cliente") for c in datos_tabla_clientes]
	print(f"No se obtuvo ventas desde API — generando {SIM_VENTAS} simuladas desde utils")
	datos_tabla_ventas = generar_simulacion_ventas(SIM_VENTAS, cliente_ids=cliente_ids)

ensure_ids(datos_tabla_ventas, "id_venta")
data_frame_ventas = pd.DataFrame(datos_tabla_ventas)
# Pasamos el DataFrame de clientes limpio para que limpiar_ventas pueda mapear cliente_id si hace falta
data_frame_limpio_ventas = limpiar_ventas(data_frame_ventas, clientes_df=data_frame_limpio_clientes)

# Si la limpieza deja pocas ventas, generar más simuladas
if len(data_frame_limpio_ventas) < SIM_VENTAS:
	attempts = 0
	while len(data_frame_limpio_ventas) < SIM_VENTAS and attempts < 3:
		need = SIM_VENTAS - len(data_frame_limpio_ventas)
		cliente_ids = data_frame_limpio_clientes["id_cliente"].tolist() if not data_frame_limpio_clientes.empty else [None]
		print(f"Generando {need} ventas simuladas adicionales (intento {attempts+1})")
		nuevas = generar_simulacion_ventas(need, cliente_ids=cliente_ids)
		datos_tabla_ventas.extend(nuevas)
		ensure_ids(datos_tabla_ventas, "id_venta")
		data_frame_ventas = pd.DataFrame(datos_tabla_ventas)
		data_frame_limpio_ventas = limpiar_ventas(data_frame_ventas, clientes_df=data_frame_limpio_clientes)
		attempts += 1
	if len(data_frame_limpio_ventas) < SIM_VENTAS:
		print(f"Warning: solo se obtuvieron {len(data_frame_limpio_ventas)} ventas limpias tras intentos de simulación")

# ------------------ Generación/limpieza de detalle (antes de transformar ventas)
datos_tabla_detalleventa = consumir_tabla_detalleventa()

if not datos_tabla_detalleventa:
	# generar a partir de ventas y productos simulados/obtenidos
	venta_ids = [v.get("id_venta") for v in datos_tabla_ventas]
	producto_ids = [p.get("id_producto") for p in datos_tabla_productos]
	precios_map = {p.get("id_producto"): p.get("precio") for p in datos_tabla_productos}
	print(f"No se obtuvo detalle-venta desde API — generando detalles simulados ({len(venta_ids)} ventas, {len(producto_ids)} productos)")
	datos_tabla_detalleventa = generar_simulacion_detalles(venta_ids, producto_ids, precios_map=precios_map, max_items=SIM_MAX_ITEMS)

ensure_ids(datos_tabla_detalleventa, "id_detalle_venta")
data_frame_detalleventa = pd.DataFrame(datos_tabla_detalleventa)
data_frame_limpio_detalleventa = limpiar_detalleventa(data_frame_detalleventa)

# Ahora sí: transformar ventas con información de detalle disponible
agrupaciones_ventas = transformar_tabla_ventas(data_frame_limpio_ventas, detalle_df=data_frame_limpio_detalleventa)
graficar_tabla_ventas(datos_crudos=data_frame_limpio_ventas, clientes_df=data_frame_limpio_clientes, detalle_df=data_frame_limpio_detalleventa)

# Ahora que tenemos ventas limpias, generar transformaciones y gráficas de clientes
try:
	agrupaciones_clientes = transformar_tabla_clientes(data_frame_limpio_clientes, ventas_df=data_frame_limpio_ventas)
	graficar_tabla_clientes(datos_crudos=data_frame_limpio_clientes, ventas_df=data_frame_limpio_ventas)
except Exception as e:
	print(f"Warning: no se pudieron generar gráficas/transformaciones de clientes: {e}")


# ── Detalle de venta ───────────────────────────────────────────────────────────
# (ya procesado antes de transformar ventas)
agrupaciones_detalleventa = transformar_tabla_detalleventa(data_frame_limpio_detalleventa, productos_df=data_frame_limpio_productos)
graficar_tabla_detalleventa(datos_crudos=data_frame_limpio_detalleventa, ventas_crudos=data_frame_ventas, productos_crudos=data_frame_limpio_productos)

# Generar gráficos de productos enriquecidos con detalle (stock vs demanda, revenue por categoría)
try:
	graficar_tabla_productos(datos_crudos=data_frame_limpio_productos, detalle_crudos=data_frame_limpio_detalleventa)
except Exception as e:
	print(f"Warning: no se pudieron generar gráficas de productos con detalle: {e}")