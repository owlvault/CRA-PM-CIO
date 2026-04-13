import pandas as pd
import json
import datetime
import math
import sys

try:
    file_path = r"C:\Users\ccarvajalino\CRA\Grupo de Ciencia de Datos - Documentos\CD01_PlaneacionySeguimientodeProyecto\PS02_PORTAFOLIO_PRODUCTOS\Backlog y actividades.xlsx"
    df = pd.read_excel(file_path, sheet_name="2Backlog")
except Exception as e:
    with open("data_summary2.json", "w", encoding="utf-8") as f:
        json.dump({"error": str(e)}, f)
    sys.exit(1)

# Columns based on correct indices matching names:
# 2: Servicio / Segmento
# 4: Producto / Módulo
# 6: Proyecto / Necesidad Global
# 8: Fecha Regitro
# 14: Fecha Fase
# 15: Fecha Producto
# 17: Responsable Ciencia Datos
# 18: Fase
df_filtered = df.iloc[:, [2, 4, 6, 8, 14, 15, 18, 17]].copy()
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

df_filtered["FechaRegistroStr"] = df_filtered["FechaRegistro"].apply(clean_date)
df_filtered["FechaCambioFaseStr"] = df_filtered["FechaCambioFase"].apply(clean_date)
df_filtered["FechaEntregaStr"] = df_filtered["FechaEntrega"].apply(clean_date)

today = datetime.datetime.now()

records = []
for index, row in df_filtered.iterrows():
    if pd.isna(row["ObjetivoGlobal"]) and pd.isna(row["KeyResult"]):
        continue
        
    linea = str(row["LineaNegocio"]) if not pd.isna(row["LineaNegocio"]) else "N/A"
    kr = str(row["KeyResult"]) if not pd.isna(row["KeyResult"]) else "N/A"
    obj = str(row["ObjetivoGlobal"]) if not pd.isna(row["ObjetivoGlobal"]) else "N/A"
    estado = str(row["Estado"]) if not pd.isna(row["Estado"]) else "Desconocido"
    resp = str(row["Responsable"]) if not pd.isna(row["Responsable"]) else "N/A"
    
    # Clean strings
    estado = estado.strip()
    resp = resp.strip()
    
    # Calculate stale days
    f_cambio = row["FechaCambioFase"]
    stale_days = 0
    is_stale = False
    
    if not pd.isna(f_cambio) and isinstance(f_cambio, datetime.datetime):
        stale_days = (today - f_cambio).days
        if stale_days > 5 and estado.lower() not in ["finalizado", "cancelado", "cerrado"]:
            is_stale = True

    records.append({
        "LineaNegocio": linea,
        "KeyResult": kr,
        "ObjetivoGlobal": obj,
        "FechaRegistro": row["FechaRegistroStr"],
        "FechaCambioFase": row["FechaCambioFaseStr"],
        "FechaEntrega": row["FechaEntregaStr"],
        "Estado": estado,
        "Responsable": resp,
        "StaleDays": stale_days,
        "IsStale": is_stale
    })

objetivos_stats = {}
for r in records:
    obj = r["ObjetivoGlobal"]
    if obj not in objetivos_stats:
        objetivos_stats[obj] = {"total": 0, "finalizados": 0, "estancados": 0}
    objetivos_stats[obj]["total"] += 1
    if "finalizado" in r["Estado"].lower():
        objetivos_stats[obj]["finalizados"] += 1
    if r["IsStale"]:
        objetivos_stats[obj]["estancados"] += 1

resp_stats = {}
for r in records:
    resp = r["Responsable"]
    if resp == "N/A": continue
    if resp not in resp_stats:
        resp_stats[resp] = {"finalizados": 0, "pendientes": 0, "total": 0, "estancados": 0}
    
    resp_stats[resp]["total"] += 1
    if "finalizado" in r["Estado"].lower():
        resp_stats[resp]["finalizados"] += 1
    elif "cancelado" not in r["Estado"].lower() and "cerrado" not in r["Estado"].lower():
        resp_stats[resp]["pendientes"] += 1
        
    if r["IsStale"]:
        resp_stats[resp]["estancados"] += 1

out = {
    "records": records,
    "objetivos_stats": objetivos_stats,
    "resp_stats": resp_stats
}

with open("data_summary2.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print("Done")
