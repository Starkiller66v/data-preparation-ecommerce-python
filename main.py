# PROYECTO MÓDULO 4 - PREPARACIÓN DE DATOS
# Autor: Alejandro González Cayuhan
# Descripción:
# Proyecto integrador que aplica generación, limpieza, transformación, integración y
# agragación de datos utilizando NumPy y Pandas.

# ==== REQUISITOS ====
# NumPy
# Pandas
# openpyxl (para exportación a Excel)

# ===========================================================================================================================================

# L E C C I Ó N  1: Generación  de  Datos  con NumPy

import numpy as np

# ( 1 ) Definición de semilla --> Resultados reproducibles
np.random.seed(42)

# ( 2 ) Definición del tamaño del dataset
n_clientes = 100;

# ( 3 ) Generación de IDs de Clientes
# IDs únicos: esto simula una clave primaria
cliente_id = np.arange(1, n_clientes + 1);

# ( 4 ) Generación de Edades 
edades = np.random.randint(18, 70, size=n_clientes);

# ( 5 ) Generación Montos de Compra
# Aplico distribución normal para simular gasto promedio
montos_compra = np.random.normal(loc=50000, scale=15000, size=n_clientes);

# Fuerzo a que no existan montos negativos
montos_compra = np.clip(montos_compra, a_min=1000, a_max=None);

# ( 6 ) Cantidad de compras por cliente
cantidad_compras = np.random.randint(1, 15, size=n_clientes);

# Quiero ver el origen de los datos:
print("\n", cliente_id)
print("\n", edades)
print("\n", montos_compra)
print("\n", cantidad_compras, "\n")


# ( 7 ) Operaciones básicas
promedio_edad = np.mean(edades);
promedio_monto = np.mean(montos_compra);
total_compras = np.sum(cantidad_compras);

# Respondiendo a las preguntas
print("Edad promedio de clientes:", promedio_edad)
print("Monto promedio de compra:", promedio_monto)
print("Cantidad total de compras:", total_compras)

# ( 8 ) Preparación de datos para Pandas
# NumPy prepara. Pandas analiza.
datos_clientes = {
    "cliente_id": cliente_id,
    "edad": edades,
    "monto_compra": montos_compra,
    "cantidad_compras": cantidad_compras
}

# ( 9 ) Creación de array estructurado
dtype = [
    ("cliente_id", "i4"),
    ("edad", "i4"),
    ("monto_compra", "f8"),
    ("cantidad_compras", "i4")
]

dataset = np.zeros(n_clientes, dtype=dtype)

dataset["cliente_id"] = cliente_id
dataset["edad"] = edades
dataset["monto_compra"] = montos_compra
dataset["cantidad_compras"] = cantidad_compras

# ( 10 ) Guardar el dataset como archivo .npy
# Esto guarda el array estructurado completo en un solo archivo
np.save("clientes_dataset.npy", dataset)

print("Dataset guardado como clientes_dataset.npy")


# ===========================================================================================================================================

# L E C C I Ó N  2: CARGA Y ANÁLISIS EN PANDAS

import pandas as pd

# ( 1 ) Cargo el archivo .npy
dataset_cargado = np.load("clientes_dataset.npy", allow_pickle=True)

# ( 2 ) Convertimos en DataFrame
# Pandas permite indexación po columnas, filtros, etc
df = pd.DataFrame(dataset_cargado)

# ( 3 ) Inspección Inicial

# ¿los datos se ven coherentes?
# ¿algún valo extraño evidente?
print("\nPrimeras filas:")
print(df.head())

# ¿cuantos registros?
# ¿hay valores nulos?
# ¿qué tipos asignó Pandas?
print("\nInformación estructural:")
print(df.info())

# ¿promedios razonables?
# ¿desviación alta?
# ¿valores extremos?
print("\nEstadística descriptiva:")
print(df.describe())

# Comparación contra dtype original de NumPy
# ¿hubo reinterpretación?
print("\nTipos de datos finales:")
print(df.dtypes)


# ( 4 ) Exportación a CSV
# CSV es interoperable (Excel, Power BI, SQL, etc.)
df.to_csv("clientes_base.csv", index=False)

# ===========================================================================================================================================
# L E C C I Ó N 3: OBTENCIÓN DE DATOS DESDE ARCHIVOS

# ( 1 ) Simulación de datos desde "Excel"
df_excel = df.copy()
df_excel["canal"] = np.random.choice(
    ["Web", "App", "Tienda"],
     size=len(df)
)

print("\nVista fuente Excel simulada:")
print(df_excel.head())

# ( 2 ) Simulación de datos desde Web
df_web = pd.DataFrame({
    "cliente_id": df["cliente_id"],
    "segmento": np.random.choice(
        ["Premium", "Regular", "Bajo"],
        size=len(df)
    )
})

print("\nVista fuente Web simulada:")
print(df_web.head())

# ( 3 ) Integración (Merge)
df_unificado = df.merge(
    df_excel[["cliente_id", "canal"]],
    on="cliente_id"
)

df_unificado = df_unificado.merge(
    df_web,
    on="cliente_id"
)

print("\nDataFrame unificado:")
print(df_unificado.head())


# ( 4 ) Guardado
df_unificado.to_csv("clientes_unificados.csv", index=False)

print(df_unificado.shape)


# ===========================================================================================================================================
# L E C C I Ó N 4: Manejo de valores perdidos y outliers

# Trabajando sobre el DataFrame Unificado...
df_limpio = df_unificado.copy()

# ( 1 ) Introducción de valores nulos (simulación)

# Podemos suponer que el dataset no tiene valores nulos y, por ende, está perfecto. 
# En la vida real, casi nunca ocurre.
df_limpio.loc[
    df_limpio.sample(frac=0.05).index,
    "edad"
] = np.nan

print("\nCantidad de nulos por columna:")
print(df_limpio.isnull().sum())

# ( 2 ) Imputación de valores nulos
# Podria suponer que rellenar con la media siempre es buena idea. NO SIEMPRE. Puede distorsionar distribución.
media_edad = df_limpio["edad"].mean()
df_limpio["edad"] = df_limpio["edad"].fillna(media_edad)

print("\nNulos después de imputación:")
print(df_limpio.isnull().sum())

# ( 3 ) Detección de Outliers (IQR)
# Supuesto: Los valores extremos siempre deben eliminarse. No necesariamente. A veces son información valiosa.

Q1 = df_limpio["monto_compra"].quantile(0.25)
Q3 = df_limpio["monto_compra"].quantile(0.75)
IQR = Q3 - Q1

limite_inferior = Q1 - 1.5*IQR
limite_superior = Q3 + 1.5*IQR

print("\nLímites de Outliers:")
print("Inferior:", limite_inferior)
print("Superior:", limite_superior)

# Filtración
df_limpio = df_limpio[
    (df_limpio["monto_compra"] >= limite_inferior) &
    (df_limpio["monto_compra"] <= limite_superior)
]

print("\nShape después de eliminar outliers:")
print(df_limpio.shape)

# ( 4 ) Eliminación de duplicados
# Supuesto: no hay duplicados porque yo no los creé.
df_limpio = df_limpio.drop_duplicates()

print("\nShape final después de limpieza:")
print(df_limpio.shape)

# Guardamos
df_limpio.to_csv("clientes_limpios.csv", index=False)


# ===========================================================================================================================================
# L E C C I Ó N 5: DATA WRANGLING

df_transformado = df_limpio.copy()

# ( 1 ) Ticket promedio por cliente
# Supuesto: monto real refleja comportamiento real.
# No necesariamente. Dos clientes pueden gastar lo mismo, pero uno compra muchas veces y otro pocas.

df_transformado["ticket_promedio"] = (
    df_transformado["monto_compra"] / df_transformado["cantidad_compras"]
)

print("\nVista con ticket promedio:")
print(df_transformado.head())

# ( 2 ) Creación de rango de edad
df_transformado["rango_edad"] = pd.cut(
    df_transformado["edad"],
    bins=[18, 30, 45, 60, 70],
    labels = ["18-30", "31-45", "46-60", "60+"]
)

print("\nDistribución por rangos de edad:")
print(df_transformado["rango_edad"].value_counts())

# ( 3 ) Revisión de Tipos
# Pregunta: ¿rango_edad es string? ¿es categoría?
print("\nTipos después de transformación:")
print(df_transformado.dtypes)

# Guardo versión transformada
df_transformado.to_csv("clientes_transformados.csv", index=False)

# ===========================================================================================================================================
# L E C C I Ó N 6: Agrupamiento y Pivoteo de Datos

# Trabajo sobre el dataset transformado
df_final = df_transformado.copy()

# ( 1 ) Agrupamiento por segmento


resumen_segmento = df_final.groupby("segmento").agg({
    "monto_compra": "mean",
    "cantidad_compras": "sum",
    "ticket_promedio": "mean"
}).reset_index()

print("\nResumen por segmento:")
print(resumen_segmento)

# ( 2 ) Agrupamiento por edad

resumen_edad = df_final.groupby("rango_edad", observed=True).agg({
    "monto_compra": "mean",
    "cantidad_compras": "mean"
}).reset_index()

print("\nResumen por rango de edad:")
print(resumen_edad)

# ( 3 ) Uso de pivot()
tabla_pivot = df_final.pivot_table(
    values="monto_compra",
    index="segmento",
    columns="canal",
    aggfunc="mean"
)

print("\nTabla Pivot - Monto promedio por segmento y canal:")
print(tabla_pivot)

# ( 4 ) Uso de melt() : convierte formato ancho a largo. 
df_melt = pd.melt(
    resumen_segmento,
    id_vars="segmento",
    value_vars=["monto_compra", "cantidad_compras", "ticket_promedio"],
    var_name="metricas",
    value_name="valor"
)

print("\nTabla en formato largo (melt):")
print(df_melt.head())

# ( 5 ) Uso de concat(): simulando nuevos clientes
nuevos_clientes = df_final.sample(5).copy()
nuevos_clientes["cliente_id"] += 1000

df_concatenado = pd.concat([df_final, nuevos_clientes], ignore_index=True)

print("\nShape después de concat:")
print(df_concatenado.shape)

# (  ) Exportación final

resumen_segmento.to_csv("resumen_segmento.csv", index=False)
resumen_segmento.to_excel("resumen_segmento.xlsx", index=False)

resumen_edad.to_csv("resumen_edad.csv", index=False)
