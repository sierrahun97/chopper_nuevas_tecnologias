import pandas as pd
from notebook.consumo.consumo_tabla_clientes import consumir_tabla_clientes
from notebook.limpieza.limpieza_clientes import limpiar_cliente
from notebook.transformacion.transformacion_tabla_clientes import transformar_tabla_clientes
from notebook.graficos.graficos_utils import (
    graficar_barras,
    graficar_torta,
    graficar_mapa_calor,
    graficar_dispersion,
    RUTA_ASSETS
)


def graficar_tabla_clientes(ruta_destino=RUTA_ASSETS, datos_crudos=None, ventas_df=None):

    # Permite recibir datos ya obtenidos desde main.py para evitar re-consumos
    if datos_crudos is None:
        datos_crudos = consumir_tabla_clientes()

    # Se convierte la respuesta JSON / DataFrame en un DataFrame de pandas
    if isinstance(datos_crudos, pd.DataFrame):
        data_frame = datos_crudos
    else:
        data_frame = pd.DataFrame(datos_crudos)

    # Se limpia el DataFrame eliminando valores inconsistentes
    data_frame_limpio = limpiar_cliente(data_frame)

    # Se aplican las transformaciones y agrupaciones definidas para clientes
    transformaciones = transformar_tabla_clientes(data_frame_limpio, ventas_df=ventas_df)

    # 1. Dominio de email (top)
    if not transformaciones["emailDomainCounts"].empty:
        graficar_barras(
            transformaciones["emailDomainCounts"].head(10),
            "email_dominio",
            "count",
            titulo="Top dominios de email entre clientes",
            color_barras="#2196F3",
            nombre_archivo="clientes_top_dominios_email.png",
            ruta_destino=ruta_destino
        )

    # 2. Proporción de emails válidos vs inválidos
    if not transformaciones["emailValidityCounts"].empty:
        # renombrar columna booleana para etiquetas si existe
        df_val = transformaciones["emailValidityCounts"].copy()
        df_val["email_valido"] = df_val["email_valido"].astype(str).replace({"True":"válido","False":"inválido"}) if "email_valido" in df_val.columns else df_val["email_valido"]
        # Asegurar columnas esperadas
        if "email_valido" in df_val.columns:
            graficar_torta(
                df_val,
                "email_valido",
                "count",
                titulo="Proporción de emails válidos vs inválidos",
                lista_colores=["#4CAF50", "#E91E63"],
                nombre_archivo="clientes_email_validez_porcentaje.png",
                ruta_destino=ruta_destino
            )

    # 3. Prefijos telefónicos (top)
    if not transformaciones["phonePrefixCounts"].empty:
        graficar_barras(
            transformaciones["phonePrefixCounts"].head(10),
            "telefono_prefijo",
            "count",
            titulo="Top prefijos telefónicos",
            color_barras="#9C27B0",
            nombre_archivo="clientes_top_prefijos_telefono.png",
            ruta_destino=ruta_destino
        )

    # 4. Top clientes por gasto y por frecuencia (si existen)
    if not transformaciones["topClientesPorGasto"].empty:
        t = transformaciones["topClientesPorGasto"].copy()
        t["label"] = t["nombre_cliente"].fillna(t["id_cliente"].astype(str))
        graficar_barras(
            t.head(10),
            "label",
            "total_gastado",
            titulo="Top clientes por gasto",
            color_barras="#FF9800",
            nombre_archivo="clientes_top_por_gasto.png",
            ruta_destino=ruta_destino
        )

    if not transformaciones["topClientesPorFrecuencia"].empty:
        tf = transformaciones["topClientesPorFrecuencia"].copy()
        tf["label"] = tf["nombre_cliente"].fillna(tf["id_cliente"].astype(str))
        graficar_barras(
            tf.head(10),
            "label",
            "conteo_ventas",
            titulo="Top clientes por número de compras",
            color_barras="#4CAF50",
            nombre_archivo="clientes_top_por_frecuencia.png",
            ruta_destino=ruta_destino
        )

    # 5. RFM: dispersión frequency vs monetary
    if not transformaciones["rfm"].empty:
        rfm_df = transformaciones["rfm"].copy()
        graficar_dispersion(
            rfm_df,
            "frequency",
            "monetary",
            tamaño_col="recency",
            color_col="rfm_score",
            titulo="RFM: frecuencia vs gasto (tamaño=recencia)",
            nombre_archivo="clientes_rfm_dispersion.png",
            ruta_destino=ruta_destino
        )
