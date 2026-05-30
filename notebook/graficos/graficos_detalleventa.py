import pandas as pd
from notebook.consumo.consumo_tabla_detalleventa import consumir_tabla_detalleventa
from notebook.consumo.consumo_tabla_ventas import consumir_tabla_ventas
from notebook.limpieza.limpieza_detalleventa import limpiar_detalleventa
from notebook.transformacion.transformacion_tabla_detalleventa import transformar_tabla_detalleventa
from notebook.graficos.graficos_utils import (
    graficar_barras,
    graficar_lineas,
    graficar_torta,
    graficar_mapa_calor,
    graficar_dispersion,
    RUTA_ASSETS
)


def graficar_tabla_detalleventa(ruta_destino=RUTA_ASSETS, datos_crudos=None, ventas_crudos=None, productos_crudos=None):

    # Obtener detalles (permite pasar datos precargados desde main.py)
    if datos_crudos is None:
        datos_crudos = consumir_tabla_detalleventa()

    # Comprobar si hay que usar fallback desde ventas anidadas
    should_fallback = False
    if datos_crudos is None:
        should_fallback = True
    elif isinstance(datos_crudos, pd.DataFrame) and datos_crudos.empty:
        should_fallback = True
    elif isinstance(datos_crudos, (list, tuple)) and len(datos_crudos) == 0:
        should_fallback = True

    if should_fallback:
        detalles_flat = []
        try:
            if ventas_crudos is None:
                ventas = consumir_tabla_ventas()
            else:
                ventas = ventas_crudos if isinstance(ventas_crudos, list) else ventas_crudos.to_dict("records")

            for v in ventas:
                for d in (v.get("detallesVenta") or []):
                    detalle = {
                        "id_detalle_venta": d.get("id_detalle_venta") or d.get("id"),
                        "venta_id": v.get("id_venta") or v.get("id"),
                        "producto_id": None,
                        "cantidad": d.get("cantidad"),
                        "precio_unitario": d.get("precio_unitario"),
                        "subtotal": d.get("subtotal"),
                    }
                    producto = d.get("producto") or {}
                    if isinstance(producto, dict):
                        detalle["producto_id"] = producto.get("id_producto") or producto.get("id")
                    else:
                        detalle["producto_id"] = d.get("producto_id")
                    detalles_flat.append(detalle)
            datos_crudos = detalles_flat
        except Exception:
            pass

    # Normalizar a DataFrame
    if isinstance(datos_crudos, pd.DataFrame):
        df = datos_crudos
    else:
        df = pd.DataFrame(datos_crudos)

    # Limpieza
    df_limpio = limpiar_detalleventa(df)

    # Transformaciones (si se pasa productos_crudos, se usará para categorías/stock)
    prod_df = productos_crudos if isinstance(productos_crudos, pd.DataFrame) else (pd.DataFrame(productos_crudos) if productos_crudos is not None else None)
    transformaciones = transformar_tabla_detalleventa(df_limpio, productos_df=prod_df)

    # Top productos por revenue
    if not transformaciones["topProductsByRevenue"].empty:
        tp = transformaciones["topProductsByRevenue"].copy()
        tp["label"] = tp["nombre_producto"].fillna(tp["producto_id"].astype(str))
        graficar_barras(
            tp.head(10),
            "label",
            "revenue",
            titulo="Top productos por revenue",
            color_barras="#2196F3",
            nombre_archivo="detalleventa_top_productos_revenue.png",
            ruta_destino=ruta_destino
        )

    # Top productos por unidades vendidas
    if not transformaciones["topProductsByUnits"].empty:
        tu = transformaciones["topProductsByUnits"].copy()
        tu["label"] = tu["nombre_producto"].fillna(tu["producto_id"].astype(str))
        graficar_barras(
            tu.head(10),
            "label",
            "units_sold",
            titulo="Top productos por unidades vendidas",
            color_barras="#9C27B0",
            nombre_archivo="detalleventa_top_productos_unidades.png",
            ruta_destino=ruta_destino
        )

    # Revenue por categoría
    if not transformaciones["revenueByCategory"].empty:
        graficar_barras(
            transformaciones["revenueByCategory"],
            "categoria_producto",
            "revenue",
            titulo="Revenue por categoría de producto",
            color_barras="#4CAF50",
            nombre_archivo="detalleventa_revenue_por_categoria.png",
            ruta_destino=ruta_destino
        )

    # Stock vs demanda (turnover)
    if not transformaciones["stockVsDemand"].empty:
        svd = transformaciones["stockVsDemand"].copy()
        graficar_dispersion(
            svd,
            "stock",
            "units_sold",
            tamaño_col="turnover",
            color_col="turnover",
            titulo="Stock vs Unidades vendidas (turnover)",
            nombre_archivo="detalleventa_stock_vs_demanda.png",
            ruta_destino=ruta_destino
        )

    # Promedio del precio unitario por producto (serie)
    if not transformaciones.get("avgPriceByProduct", pd.DataFrame()).empty:
        graficar_lineas(
            transformaciones["avgPriceByProduct"],
            "producto_id",
            "avg_unit_price",
            titulo="Precio unitario promedio por producto",
            color_linea="#9C27B0",
            nombre_archivo="detalleventa_precio_unitario_promedio.png",
            ruta_destino=ruta_destino
        )

    # Detalles por venta y subtotal por venta (útil para detectar pedidos grandes o anómalos)
    if not transformaciones.get("detallesPorVenta", pd.DataFrame()).empty:
        graficar_barras(
            transformaciones["detallesPorVenta"].head(20),
            "venta_id",
            "conteo_detalles",
            titulo="Conteo de líneas por venta (top 20)",
            color_barras="#FF9800",
            nombre_archivo="detalleventa_conteo_por_venta.png",
            ruta_destino=ruta_destino
        )

    if not transformaciones.get("subtotalPorVenta", pd.DataFrame()).empty:
        graficar_barras(
            transformaciones["subtotalPorVenta"].head(20),
            "venta_id",
            "sumatoria_subtotal_venta",
            titulo="Subtotal por venta (top 20)",
            color_barras="#9C27B0",
            nombre_archivo="detalleventa_subtotal_por_venta.png",
            ruta_destino=ruta_destino
        )
