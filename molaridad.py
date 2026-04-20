import pandas as pd 
#Limpie los datos (cambie las comas por puntos para que python los reconozca como decimales)

df = pd.read_csv('Data.csv', decimal=',')

#Datos calculados 
n = 29
MM_bift = 204.22

#Limpieza de datos (strip elimina espacios en blanco al inicio y final del nombre de cada analista)
df.columns = df.columns.str.strip()
df["Analista"] = df["Analista"].str.strip()

#Renombrar columnas
df = df.rename(columns={
    "m patrón (g)": "m_patron",
    "Gasto NaOH (mL)":"gasto_naoh_ml"
})

#Calculos
df["Volumen_L"] = df["gasto_naoh_ml"] / 1000
df["M_calculada"] = df["m_patron"] / (df["Volumen_L"] * MM_bift)

