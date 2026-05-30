import pandas as pd
from notebook.consumo.consumo_tabla_ventas import consumir_tabla_ventas
from notebook.limpieza.limpieza_ventas import limpiar_ventas
from notebook.transformacion.transformacion_tabla_ventas import transformar_tabla_ventas
from notebook.graficos.graficos_utils import (
    graficar_barras,
    graficar_lineas,
    graficar_lineas_multi,
    graficar_mapa_calor,
    RUTA_ASSETS
)


def graficar_tabla_ventas(ruta_destino=RUTA_ASSETS, datos_crudos=None, clientes_df=None, detalle_df=None):

    # Permite recibir datos ya obtenidos desde main.py para evitar re-consumos
    if datos_crudos is None:
        datos_crudos = consumir_tabla_ventas()

    # Se convierte la respuesta JSON / DataFrame en un DataFrame de pandas
    if isinstance(datos_crudos, pd.DataFrame):
        data_frame = datos_crudos
    else:
        data_frame = pd.DataFrame(datos_crudos)

    # Se limpia el DataFrame eliminando valores inconsistentes
    data_frame_limpio = limpiar_ventas(data_frame, clientes_df=clientes_df)

    # Se aplican las transformaciones y agrupaciones definidas para ventas
    transformaciones = transformar_tabla_ventas(data_frame_limpio, detalle_df=detalle_df)

    # 1. Ingresos por fecha (con media móvil opcional)
    if not transformaciones["revenueByDate"].empty:
        df_rev = transformaciones["revenueByDate"].copy()
        # calcular media móvil 7 días si hay suficientes puntos
        if df_rev.shape[0] >= 7:
            df_rev = df_rev.sort_values("fecha")
            df_rev["moving_avg"] = df_rev["revenue"].rolling(window=7, min_periods=1).mean()
            graficar_lineas_multi(
                df_rev,
                "fecha",
                ["revenue", "moving_avg"],
                etiquetas=["Revenue", "MA(7)"],
                titulo="Ingresos por fecha (con MA7)",
                nombre_archivo="ventas_revenue_por_fecha_ma.png",
                ruta_destino=ruta_destino
            )
        else:
            graficar_lineas(
                df_rev,
                "fecha",
                "revenue",
                titulo="Ingresos por fecha",
                color_linea="#2196F3",
                nombre_archivo="ventas_revenue_por_fecha.png",
                ruta_destino=ruta_destino
            )
    else:
        print("Omitido: no hay datos de ingresos por fecha.")

    # 2. AOV por fecha y AOV global
    if not transformaciones["aovByDate"].empty:
        graficar_lineas(
            transformaciones["aovByDate"],
            "fecha",
            "aov",
            titulo="Average Order Value (AOV) por fecha",
            color_linea="#4CAF50",
            nombre_archivo="ventas_aov_por_fecha.png",
            ruta_destino=ruta_destino
        )
    else:
        print("Omitido: no hay datos de AOV por fecha.")

    print(f"AOV global: {transformaciones.get('aovGlobal')}")

    # 3. Distribución de items por orden (si hay detalle)
    if detalle_df is not None and not detalle_df.empty:
        det = detalle_df.copy()
        items_per_order = det.groupby("venta_id")["cantidad"].sum().reset_index(name="items")
        dist = items_per_order["items"].value_counts().reset_index()
        dist.columns = ["items", "orders_count"]
        dist = dist.sort_values("items")
        graficar_barras(
            dist,
            "items",
            "orders_count",
            titulo="Distribución: items por orden",
            color_barras="#9C27B0",
            nombre_archivo="ventas_items_por_orden.png",
            ruta_destino=ruta_destino
        )
    else:
        if not pd.isna(transformaciones.get("avgItemsPerOrder")):
            print(f"Avg items per order: {transformaciones.get('avgItemsPerOrder')}")

    # 4. Repeat customer rate
    if not pd.isna(transformaciones.get("repeatCustomerRate")):
        rc = transformaciones.get("repeatCustomerRate")
        df_rc = pd.DataFrame({"metric":["repeat_customer_rate"], "value":[rc]})
        graficar_barras(
            df_rc,
            "metric",
            "value",
            titulo="Repeat customer rate (%)",
            color_barras="#FF9800",
            nombre_archivo="ventas_repeat_customer_rate.png",
            ruta_destino=ruta_destino
        )
    else:
        print("Omitido: no hay datos para calcular repeat customer rate.")

    # 5. Top clientes por revenue
    if not transformaciones["revenueByClient"].empty:
        topc = transformaciones["revenueByClient"].head(10).copy()
        topc["cliente_label"] = topc["cliente_id"].astype(str)
        graficar_barras(
            topc,
            "cliente_label",
            "revenue",
            titulo="Top clientes por revenue",
            color_barras="#2196F3",
            nombre_archivo="ventas_top_clientes_revenue.png",
            ruta_destino=ruta_destino
        )
