import pandas as pd
import json
import math
import sys

try:
    file_path = r"C:\Users\ccarvajalino\CRA\Grupo de Ciencia de Datos - Documentos\CD01_PlaneacionySeguimientodeProyecto\PS02_PORTAFOLIO_PRODUCTOS\Backlog y actividades.xlsx"
    df = pd.read_excel(file_path, sheet_name="2Backlog")
except Exception as e:
    print(json.dumps({"error": str(e)}))
    sys.exit(1)

# Columns to extract:
# C (2): Servicio / Segmento (Programa) -> LineaNegocio
# E (4): Producto / Módulo -> KeyResult
# G (6): Proyecto / Necesidad Global -> ObjetivoGlobal
# I (8): Fecha Registro
# L (11): Fecha Cambio Fase
# M (12): Fecha Entrega Producto
# P (15): Fase -> Estado
# R (17): Responsable Ciencia Datos -> Responsable

df_filtered = df.iloc[:, [2, 4, 6, 8, 11, 12, 15, 17]].copy()
df_filtered.columns = [
    "LineaNegocio", "KeyResult", "ObjetivoGlobal", 
    "FechaRegistro", "FechaCambioFase", "FechaEntrega", 
    "Estado", "Responsable"
]

def clean_date(d):
    if pd.isna(d):
        return None
    try:
        return d.strftime("%Y-%m-%d")
    except:
        return str(d)

df_filtered["FechaRegistro"] = df_filtered["FechaRegistro"].apply(clean_date)
df_filtered["FechaCambioFase"] = df_filtered["FechaCambioFase"].apply(clean_date)
df_filtered["FechaEntrega"] = df_filtered["FechaEntrega"].apply(clean_date)

records = []
for index, row in df_filtered.iterrows():
    if pd.isna(row["ObjetivoGlobal"]) and pd.isna(row["KeyResult"]):
        continue
    records.append({
        "LineaNegocio": str(row["LineaNegocio"]) if not pd.isna(row["LineaNegocio"]) else "N/A",
        "KeyResult": str(row["KeyResult"]) if not pd.isna(row["KeyResult"]) else "N/A",
        "ObjetivoGlobal": str(row["ObjetivoGlobal"]) if not pd.isna(row["ObjetivoGlobal"]) else "N/A",
        "FechaRegistro": row["FechaRegistro"],
        "FechaCambioFase": row["FechaCambioFase"],
        "FechaEntrega": row["FechaEntrega"],
        "Estado": str(row["Estado"]) if not pd.isna(row["Estado"]) else "N/A",
        "Responsable": str(row["Responsable"]) if not pd.isna(row["Responsable"]) else "N/A",
    })

print(json.dumps(records, ensure_ascii=False))
