import pandas as pd


def transformar_tabla_detalleventa(data_frame_limpio, productos_df=None):
    """
    Genera métricas de negocio desde detalle de ventas:
    - unidades vendidas y revenue por producto
    - top productos por revenue/unidades
    - revenue y unidades por categoría (si se pasa productos_df)
    - stock vs demanda (si se pasa productos_df)
    """

    df = data_frame_limpio.copy()

    # Unidades vendidas por producto
    unidades = df.groupby("producto_id")["cantidad"].sum().reset_index(name="units_sold")

    # Revenue por producto
    revenue = df.groupby("producto_id")["subtotal"].sum().reset_index(name="revenue")

    # Top productos por revenue y por unidades
    top_revenue = revenue.sort_values("revenue", ascending=False).reset_index(drop=True)
    top_unidades = unidades.sort_values("units_sold", ascending=False).reset_index(drop=True)

    # Promedio precio unitario por producto
    precio_prom = df.groupby("producto_id")["precio_unitario"].mean().reset_index(name="avg_unit_price")

    # Agregar conteo de líneas por venta
    detalles_por_venta = df.groupby("venta_id")["id_detalle_venta"].count().reset_index(name="conteo_detalles")

    # Sumatoria subtotal por venta (monto de la orden calculado desde detalle)
    subtotal_por_venta = df.groupby("venta_id")["subtotal"].sum().reset_index(name="sumatoria_subtotal_venta")

    # Inicializar estructuras dependientes de productos
    revenue_by_category = pd.DataFrame(columns=["categoria_producto", "units_sold", "revenue"]) 
    stock_vs_demand = pd.DataFrame(columns=["producto_id", "stock", "units_sold", "turnover"]) 

    if productos_df is not None and not productos_df.empty:
        prod = productos_df.copy()
        # Normalizar clave para merge: buscar id_producto o crear a partir de index
        if "id_producto" not in prod.columns:
            prod["id_producto"] = prod.index + 1

        prod_keys = prod[["id_producto", "nombre_producto", "categoria_producto", "stock"]].copy()
        # Asegurar tipos
        prod_keys["id_producto"] = pd.to_numeric(prod_keys["id_producto"], errors="coerce")
        top_revenue["producto_id"] = pd.to_numeric(top_revenue["producto_id"], errors="coerce")
        top_unidades["producto_id"] = pd.to_numeric(top_unidades["producto_id"], errors="coerce")

        # Join para obtener nombre y categoria en resumenes
        top_revenue = top_revenue.merge(prod_keys, how="left", left_on="producto_id", right_on="id_producto")
        top_unidades = top_unidades.merge(prod_keys, how="left", left_on="producto_id", right_on="id_producto")

        # Revenue y unidades por categoria
        merged = revenue.merge(unidades, on="producto_id", how="outer").fillna(0)
        merged["producto_id"] = pd.to_numeric(merged["producto_id"], errors="coerce")
        merged = merged.merge(prod_keys[["id_producto", "categoria_producto"]], left_on="producto_id", right_on="id_producto", how="left")
        revenue_by_category = merged.groupby("categoria_producto").agg(units_sold=("units_sold","sum"), revenue=("revenue","sum")).reset_index()

        # Stock vs demanda
        stock_vs = merged.groupby("producto_id").agg(units_sold=("units_sold","sum")).reset_index()
        stock_vs = stock_vs.merge(prod_keys[["id_producto","stock","nombre_producto"]], left_on="producto_id", right_on="id_producto", how="left")
        stock_vs["turnover"] = stock_vs.apply(lambda r: (r["units_sold"] / r["stock"]) if r["stock"] and r["stock"]>0 else float("nan"), axis=1)
        stock_vs_demand = stock_vs.rename(columns={"id_producto":"producto_id"})[["producto_id","stock","units_sold","turnover","nombre_producto"]]

    transformacion_resumen = {
        "unitsSoldByProduct": unidades.reset_index(drop=True),
        "revenueByProduct": revenue.reset_index(drop=True),
        "topProductsByRevenue": top_revenue.reset_index(drop=True),
        "topProductsByUnits": top_unidades.reset_index(drop=True),
        "avgPriceByProduct": precio_prom.reset_index(drop=True),
        "detallesPorVenta": detalles_por_venta.reset_index(drop=True),
        "subtotalPorVenta": subtotal_por_venta.reset_index(drop=True),
        "revenueByCategory": revenue_by_category.reset_index(drop=True),
        "stockVsDemand": stock_vs_demand.reset_index(drop=True)
    }

    return transformacion_resumen
