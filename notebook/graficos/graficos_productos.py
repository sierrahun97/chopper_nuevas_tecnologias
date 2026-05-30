import pandas as pd
from notebook.consumo.consumo_tabla_productos import consumir_tabla_productos
from notebook.limpieza.limpieza_productos import limpiar_productos
from notebook.transformacion.transformacion_tabla_productos import transformar_tabla_productos
from notebook.transformacion.transformacion_tabla_detalleventa import transformar_tabla_detalleventa
from notebook.graficos.graficos_utils import graficar_dispersion
from notebook.graficos.graficos_utils import (
    graficar_barras,
    graficar_lineas,
    graficar_torta,
    graficar_mapa_calor,
    RUTA_ASSETS
)


def graficar_tabla_productos(ruta_destino=RUTA_ASSETS, datos_crudos=None, detalle_crudos=None):

    # Permite recibir datos ya obtenidos desde main.py para evitar re-consumos
    if datos_crudos is None:
        datos_crudos = consumir_tabla_productos()

    # Se convierte la respuesta JSON / DataFrame en un DataFrame de pandas
    if isinstance(datos_crudos, pd.DataFrame):
        data_frame = datos_crudos
    else:
        data_frame = pd.DataFrame(datos_crudos)

    # Se limpia el DataFrame eliminando valores inconsistentes
    data_frame_limpio = limpiar_productos(data_frame)

    # Se aplican las transformaciones y agrupaciones definidas para productos
    transformaciones = transformar_tabla_productos(data_frame_limpio)

    # Si se provee detalle, calcular métricas de demanda que complementan productos
    detalle_transforms = None
    if detalle_crudos is not None:
        if isinstance(detalle_crudos, pd.DataFrame):
            detalle_df = detalle_crudos
        else:
            detalle_df = pd.DataFrame(detalle_crudos)
        try:
            detalle_transforms = transformar_tabla_detalleventa(detalle_df, productos_df=data_frame_limpio)
        except Exception:
            detalle_transforms = None

    # 1. Gráfico de barras: cantidad de productos disponibles por categoría
    graficar_barras(
        transformaciones["conteoProductosPorCategoria"],
        "categoria_producto",
        "conteo",
        titulo="Conteo de productos por categoría",
        color_barras="#4CAF50",
        nombre_archivo="productos_conteo_por_categoria.png",
        ruta_destino=ruta_destino
    )

    # 2. Gráfico de líneas: precio promedio de los productos por categoría
    graficar_lineas(
        transformaciones["promedioPrecioPorCategoria"],
        "categoria_producto",
        "promedio_precio",
        titulo="Precio promedio por categoría",
        color_linea="#E91E63",
        nombre_archivo="productos_precio_promedio_por_categoria.png",
        ruta_destino=ruta_destino
    )

    # 3. Gráfico de torta: proporción de productos con descuento VIP por categoría
    graficar_torta(
        transformaciones["conteoProductosConDescuentoVip"],
        "categoria_producto",
        "conteo_con_descuento",
        titulo="Productos con descuento VIP por categoría",
        lista_colores=["#FF9800", "#2196F3", "#4CAF50", "#E91E63", "#9C27B0"],
        nombre_archivo="productos_descuento_vip_por_categoria.png",
        ruta_destino=ruta_destino
    )

    # 4. Gráfico de barras: stock total acumulado por categoría de producto
    graficar_barras(
        transformaciones["sumatoriaStockPorCategoria"],
        "categoria_producto",
        "sumatoria_stock",
        titulo="Stock total por categoría",
        color_barras="#9C27B0",
        nombre_archivo="productos_stock_por_categoria.png",
        ruta_destino=ruta_destino
    )

    # 5. Mapa de calor: comparación entre precio promedio y stock total por categoría
    # Se extrae la columna de precio promedio y se etiqueta con el nombre de la métrica
    df_precio = transformaciones["promedioPrecioPorCategoria"][["categoria_producto", "promedio_precio"]].copy()
    df_precio["metrica"] = "Precio Promedio"
    df_precio = df_precio.rename(columns={"promedio_precio": "valor"})

    # Se extrae la columna de stock total y se etiqueta con el nombre de la métrica
    df_stock = transformaciones["sumatoriaStockPorCategoria"][["categoria_producto", "sumatoria_stock"]].copy()
    df_stock["metrica"] = "Stock Total"
    df_stock = df_stock.rename(columns={"sumatoria_stock": "valor"})

    # Se unen ambas métricas en un único DataFrame para alimentar el mapa de calor
    df_comparacion_metricas = pd.concat([df_precio, df_stock], ignore_index=True)

    if not df_comparacion_metricas.empty:
        graficar_mapa_calor(
            df_comparacion_metricas,
            "categoria_producto",
            "metrica",
            "valor",
            titulo="Precio promedio vs Stock total por categoría",
            paleta_color="YlOrRd",
            nombre_archivo="productos_mapa_calor_precio_stock.png",
            ruta_destino=ruta_destino
        )

    # Si hay transforms desde detalle, añadir gráficos de negocio
    if detalle_transforms is not None:
        if not detalle_transforms.get("revenueByCategory", pd.DataFrame()).empty:
            graficar_barras(
                detalle_transforms["revenueByCategory"],
                "categoria_producto",
                "revenue",
                titulo="Revenue por categoría (detalle)",
                color_barras="#FFB300",
                nombre_archivo="productos_revenue_por_categoria_detalle.png",
                ruta_destino=ruta_destino
            )

        if not detalle_transforms.get("topProductsByRevenue", pd.DataFrame()).empty:
            tp = detalle_transforms["topProductsByRevenue"].copy()
            tp["label"] = tp["nombre_producto"].fillna(tp["producto_id"].astype(str))
            graficar_barras(
                tp.head(10),
                "label",
                "revenue",
                titulo="Top productos por revenue (detalle)",
                color_barras="#2196F3",
                nombre_archivo="productos_top_by_revenue_from_detalle.png",
                ruta_destino=ruta_destino
            )

        if not detalle_transforms.get("stockVsDemand", pd.DataFrame()).empty:
            svd = detalle_transforms["stockVsDemand"].copy()
            graficar_dispersion(
                svd,
                "stock",
                "units_sold",
                tamaño_col="turnover",
                color_col="turnover",
                titulo="Stock vs demanda (productos)",
                nombre_archivo="productos_stock_vs_demanda.png",
                ruta_destino=ruta_destino
            )
