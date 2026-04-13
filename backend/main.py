from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import datetime
import re

app = FastAPI(title="CIO Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

EXCEL_PATH = r"C:\Users\ccarvajalino\CRA\Grupo de Ciencia de Datos - Documentos\CD01_PlaneacionySeguimientodeProyecto\PS02_PORTAFOLIO_PRODUCTOS\Backlog y actividades.xlsx"

def clean_date(d):
    if pd.isna(d):
        return None
    try:
        return d.strftime("%Y-%m-%d")
    except:
        return str(d)

def calculate_effort_nlp(necesidad, criterios):
    """ Módulo 2: Auto-Categorizador Asistido por NLP """
    text = str(necesidad).lower() + " " + str(criterios).lower()
    if pd.isna(necesidad) and pd.isna(criterios):
        return "Indefinido"
    
    high_effort_kws = ["arquitectura", "migración", "modelo", "predicción", "integración", "complejo", "pipeline", "rediseño"]
    medium_effort_kws = ["dashboard", "tablero", "reporte", "análisis", "limpieza", "automatización", "etl"]
    
    score = sum(1 for kw in high_effort_kws if kw in text) * 2 + sum(1 for kw in medium_effort_kws if kw in text)
    
    if score >= 2: return "Alto"
    if score == 1: return "Medio"
    return "Bajo"

def calculate_predictive_risk(stale_days, completeness):
    """ Módulo 3: Predictive Delivery Radar (Risk Scoring) """
    if completeness < 30 and stale_days > 5:
        return "Crítico (Muy Alto Riesgo)"
    if stale_days > 15:
        return "Alto"
    if stale_days > 5 or completeness < 50:
        return "Medio"
    return "Controlado"

@app.get("/api/backlog")
def get_backlog_data():
    try:
        df = pd.read_excel(EXCEL_PATH, sheet_name="2Backlog")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading Excel file: {str(e)}")

    # Extracting necessary columns including new ones for the advanced modules
    df_filtered = df.iloc[:, [2, 4, 6, 8, 9, 10, 11, 14, 15, 17, 13, 19]].copy()
    df_filtered.columns = [
        "LineaNegocio", "KeyResult", "ObjetivoGlobal", 
        "FechaRegistro", "PctAvance", "Necesidad", "Criterios",
        "FechaCambioFase", "FechaEntrega", 
        "Responsable", "Estado", "Prioridad"
    ]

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
        estado = str(row["Estado"]).strip() if not pd.isna(row["Estado"]) else "Desconocido"
        resp = str(row["Responsable"]).strip() if not pd.isna(row["Responsable"]) else "N/A"
        
        f_cambio = row["FechaCambioFase"]
        stale_days = 0
        is_stale = False
        
        if not pd.isna(f_cambio) and isinstance(f_cambio, datetime.datetime):
            stale_days = (today - f_cambio).days
            if stale_days > 5 and estado.lower() not in ["finalizado", "cancelado", "cerrado"]:
                is_stale = True

        # Módulo 1: Data Health (Completeness)
        fields_to_check = [row["FechaRegistro"], row["PctAvance"], row["Criterios"], row["Prioridad"]]
        filled_fields = sum(1 for field in fields_to_check if not pd.isna(field) and str(field).strip() != "")
        completeness = int((filled_fields / len(fields_to_check)) * 100)

        # Módulo 2 & 3
        nl_effort = calculate_effort_nlp(row["Necesidad"], row["Criterios"])
        risk = calculate_predictive_risk(stale_days, completeness)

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
            "IsStale": is_stale,
            "Completeness": completeness,
            "NLP_Effort": nl_effort,
            "Risk": risk
        })

    # Aggregations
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

    return {
        "records": records,
        "objetivos_stats": objetivos_stats,
        "resp_stats": resp_stats
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
