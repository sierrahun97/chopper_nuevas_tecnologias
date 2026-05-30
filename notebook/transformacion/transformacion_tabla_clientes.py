import pandas as pd


def transformar_tabla_clientes(data_frame_limpio, ventas_df=None):
    """
    Genera agrupaciones y métricas más relevantes para análisis de clientes:
    - distribución de dominios de email
    - validez de email
    - prefijos telefónicos
    - top clientes por gasto y frecuencia (si se proveen ventas)
    - RFM simplificado (recency, frequency, monetary) y segmentación
    """

    df = data_frame_limpio.copy()

    # Asegurar identificador
    if "id_cliente" not in df.columns:
        df["id_cliente"] = pd.NA

    # 1) Distribución de dominios de email
    dominios = df.groupby("email_dominio")["id_cliente"].count().reset_index(name="count").sort_values("count", ascending=False)

    # 2) Validez del email (conteo válidos / inválidos)
    validez = df.groupby("email_valido")["id_cliente"].count().reset_index(name="count").reset_index(drop=True)

    # 3) Prefijos telefónicos (top)
    prefijos = df.groupby("telefono_prefijo")["id_cliente"].count().reset_index(name="count").sort_values("count", ascending=False)

    # Inicializar estructuras vacías para métricas dependientes de ventas
    top_gasto = pd.DataFrame(columns=["id_cliente", "nombre_cliente", "total_gastado"]) 
    top_frecuencia = pd.DataFrame(columns=["id_cliente", "nombre_cliente", "conteo_ventas"]) 
    rfm = pd.DataFrame(columns=["id_cliente", "recency", "frequency", "monetary", "rfm_score", "segment"]) 

    # Si se pasan ventas, construir métricas por cliente
    if ventas_df is not None and not ventas_df.empty:
        v = ventas_df.copy()
        # Asegurar tipos y columnas
        if "cliente_id" in v.columns:
            v["cliente_id"] = pd.to_numeric(v["cliente_id"], errors="coerce")
        else:
            v["cliente_id"] = pd.NA

        v["total"] = pd.to_numeric(v["total"], errors="coerce")
        v = v[v["total"].notna()]
        if "fecha" in v.columns:
            v["fecha"] = pd.to_datetime(v["fecha"], errors="coerce")

        agrupado = v.groupby("cliente_id").agg(
            total_gastado=("total", "sum"),
            conteo_ventas=("id_venta", "count"),
            ultima_fecha=("fecha", "max")
        ).reset_index()

        # Enriquecer con nombre si está disponible
        if "nombre_cliente" in df.columns:
            nombres = df.set_index("id_cliente")["nombre_cliente"].to_dict()
            agrupado["nombre_cliente"] = agrupado["cliente_id"].map(nombres)

        # Top por gasto y frecuencia
        top_gasto = agrupado.sort_values("total_gastado", ascending=False).rename(columns={"cliente_id":"id_cliente"})[["id_cliente", "nombre_cliente", "total_gastado"]].head(20)
        top_frecuencia = agrupado.sort_values("conteo_ventas", ascending=False).rename(columns={"cliente_id":"id_cliente"})[["id_cliente", "nombre_cliente", "conteo_ventas"]].head(20)

        # RFM: recency en días desde la última venta
        referencia = v["fecha"].max() + pd.Timedelta(days=1)
        agrupado["recency"] = (referencia - agrupado["ultima_fecha"]).dt.days
        agrupado["frequency"] = agrupado["conteo_ventas"]
        agrupado["monetary"] = agrupado["total_gastado"]

        # Scoring: simple binning para recency (menor mejor) y quantiles para frequency/monetary
        try:
            agrupado["r_score"] = pd.cut(agrupado["recency"], bins=[-1,7,30,90,180,99999], labels=[5,4,3,2,1]).astype(float).fillna(1)
        except Exception:
            agrupado["r_score"] = 1

        try:
            agrupado["f_score"] = pd.qcut(agrupado["frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(float)
        except Exception:
            agrupado["f_score"] = 1

        try:
            agrupado["m_score"] = pd.qcut(agrupado["monetary"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(float)
        except Exception:
            agrupado["m_score"] = 1

        agrupado["rfm_score"] = (agrupado["r_score"].astype(float) + agrupado["f_score"].astype(float) + agrupado["m_score"].astype(float)).astype(int)
        def segmentar(x):
            if x >= 12:
                return "Top"
            if x >= 9:
                return "High"
            if x >= 6:
                return "Medium"
            return "Low"
        agrupado["segment"] = agrupado["rfm_score"].apply(segmentar)

        rfm = agrupado.rename(columns={"cliente_id":"id_cliente"})[["id_cliente","recency","frequency","monetary","rfm_score","segment"]]

    transformacion_resumen = {
        "emailDomainCounts": dominios.reset_index(drop=True),
        "emailValidityCounts": validez.reset_index(drop=True),
        "phonePrefixCounts": prefijos.reset_index(drop=True),
        "topClientesPorGasto": top_gasto.reset_index(drop=True),
        "topClientesPorFrecuencia": top_frecuencia.reset_index(drop=True),
        "rfm": rfm.reset_index(drop=True)
    }

    return transformacion_resumen
