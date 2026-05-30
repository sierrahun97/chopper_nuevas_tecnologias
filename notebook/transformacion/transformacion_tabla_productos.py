import pandas as pd


def transformar_tabla_productos(data_frame_limpio):

    #1. Conteo de productos por categoria
    agrupacion = data_frame_limpio.groupby("categoria_producto")["id_producto"].count().reset_index(name="conteo")

    #2. Sumatoria de precio por categoria para productos con stock disponible
    filtro_stock = data_frame_limpio.query("stock > 0")
    agrupacion2 = filtro_stock.groupby("categoria_producto")["precio"].sum().reset_index(name="sumatoria_precio")

    #3. Promedio de precio por categoria
    agrupacion3 = data_frame_limpio.groupby("categoria_producto")["precio"].mean().reset_index(name="promedio_precio")

    #4. Productos con descuento VIP mayor a 0
    filtro_descuento = data_frame_limpio.query("descuento_vip > 0")
    agrupacion4 = filtro_descuento.groupby("categoria_producto")["id_producto"].count().reset_index(name="conteo_con_descuento")

    #5. Sumatoria de stock por categoria
    agrupacion5 = data_frame_limpio.groupby("categoria_producto")["stock"].sum().reset_index(name="sumatoria_stock")

    transformacion_resumen = {
        "conteoProductosPorCategoria": agrupacion,
        "sumatoriaPrecioPorCategoriaConStock": agrupacion2,
        "promedioPrecioPorCategoria": agrupacion3,
        "conteoProductosConDescuentoVip": agrupacion4,
        "sumatoriaStockPorCategoria": agrupacion5
    }
    return transformacion_resumen
