import pandas as pd


def limpiar_ventas(data_frame_sucio, clientes_df=None):
    """
    Limpia la tabla de ventas.
    Si falta `cliente_id`, intenta derivarlo de otras columnas conocidas
    o mapeando con `clientes_df` (si se proporciona).
    """

    # Verificar columnas básicas obligatorias
    columnas_core = ["codigo_venta", "fecha", "total"]
    faltantes_core = [col for col in columnas_core if col not in data_frame_sucio.columns]
    if faltantes_core:
        raise ValueError(f"Faltan columnas obligatorias en ventas: {faltantes_core}")

    df = data_frame_sucio.copy()

    # Si no existe cliente_id, intentar derivarlo
    if "cliente_id" not in df.columns:
        # Renombrar id_cliente si existe
        if "id_cliente" in df.columns:
            df = df.rename(columns={"id_cliente": "cliente_id"})
        # Extraer desde una columna 'cliente' que pueda ser dict o texto
        elif "cliente" in df.columns:
            # Si el campo es un dict con clave id/id_cliente
            if df["cliente"].apply(lambda x: isinstance(x, dict)).any():
                df["cliente_id"] = df["cliente"].apply(
                    lambda x: (x.get("id") or x.get("id_cliente") or x.get("cliente_id")) if isinstance(x, dict) else pd.NA
                )
            else:
                # Intentar conversión numérica directa
                df["cliente_id"] = pd.to_numeric(df["cliente"], errors="coerce")

        # Otros nombres alternativos comunes
        elif "clienteId" in df.columns:
            df = df.rename(columns={"clienteId": "cliente_id"})
        elif "cliente_codigo" in df.columns:
            df = df.rename(columns={"cliente_codigo": "cliente_id"})

        # Si aún no existe, intentar mapear por nombre o email usando clientes_df
        if "cliente_id" not in df.columns and clientes_df is not None:
            # Construir mapas desde clientes_df si contiene identificadores
            map_id = {}
            if "id_cliente" in clientes_df.columns:
                if "nombre_cliente" in clientes_df.columns:
                    map_id.update(clientes_df.set_index("nombre_cliente")["id_cliente"].to_dict())
                if "email" in clientes_df.columns:
                    map_id.update(clientes_df.set_index("email")["id_cliente"].to_dict())

                # Si ventas tiene columna 'cliente' textual, intentar mapear
                if "cliente" in df.columns:
                    df["cliente_id"] = df["cliente"].map(map_id).astype("Int64")

    # Si después de intentos no existe, añadimos la columna vacía para no bloquear el pipeline
    if "cliente_id" not in df.columns:
        df["cliente_id"] = pd.NA

    data_frame_limpio = df

    # Rutina para evaluar textos
    columna_texto = ["codigo_venta"]
    for columna in columna_texto:
        if columna in data_frame_limpio.columns:
            data_frame_limpio[columna] = data_frame_limpio[columna].astype("string").str.strip().str.lower()

    # Limpieza de datos numericos
    data_frame_limpio["total"] = pd.to_numeric(data_frame_limpio["total"], errors="coerce")
    # convertir cliente_id si existe (si es NA no habrá efecto)
    data_frame_limpio["cliente_id"] = pd.to_numeric(data_frame_limpio["cliente_id"], errors="coerce")

    # Limpieza de FECHAS
    data_frame_limpio["fecha"] = pd.to_datetime(data_frame_limpio["fecha"], errors="coerce")
    fecha_default = pd.to_datetime("2026-01-01")
    data_frame_limpio["fecha"] = data_frame_limpio["fecha"].fillna(fecha_default)

    # Verifiquemos los valores numericos esperados
    data_frame_limpio = data_frame_limpio[data_frame_limpio["total"].notna()]
    data_frame_limpio = data_frame_limpio[data_frame_limpio["total"] >= 0]
    # No filtramos por cliente_id aquí: puede no existir en el origen y se manejará en transformaciones/graficación

    # NOVEDADES de datos vacios
    columnas_obligatorias = ["codigo_venta", "fecha", "total"]
    data_frame_limpio = data_frame_limpio.dropna(subset=columnas_obligatorias)

    return data_frame_limpio
