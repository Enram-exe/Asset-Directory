import os
import sqlite3
import pandas as pd
from fastapi import FastAPI, HTTPException, Header, UploadFile, File
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()

DB_NAME = "inventario.db"
IMG_DIR = "immagini"
os.makedirs(IMG_DIR, exist_ok=True)
app.mount("/immagini", StaticFiles(directory=IMG_DIR), name="immagini")

ADMIN_USER = "Terminee"
ADMIN_PASS = "Eli0105!"

DISPOSITIVI_INIZIALI = [
    {"cespite": "8031000000", "seriale": "CZC4317KVK", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "RDA: 3100139811 | OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    {"cespite": "8031000002", "seriale": "CZC4317KVJ", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM1", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "RDA: 3100139811 | OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    {"cespite": "8031000001", "seriale": "CZC4027KWK", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Service 02", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "i7-13700, 32GB RAM", "destinazione": "Cybertech 2024", "rda": "RDA: Note Andrea | OdA: 8000278091", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "DIR0086", "seriale": "012398457153", "modello": "Microsoft Surface Pro 10 for Business", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Tablet Touch", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 10 for Business.jpg"},
    {"cespite": "CONSUMO-440", "seriale": "RBM", "modello": "ASUS MINI PC PN64-bb7004MDE", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Mini PC Showroom", "destinazione": "TB EXPO Firenze", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/ASUS MINI PC PN64-bb7004MDE.jpg"},
    {"cespite": "GEN-01", "seriale": "RF8HB3N0TBF", "modello": "Smart Phone SAMSUNG Galaxy S7 edge", "ubicazione": "Genova", "ultima_rilevazione": "01/10/2026", "utente": "Claudio Rando", "password": "/", "os": "Android", "specifiche": "Smartphone Demo Genova", "destinazione": "Genova", "rda": "RDA: 3.100022e+09 | OdA: 8.000043e+09", "foto_url": ""},
    {"cespite": "CHI-01", "seriale": "4123115010103730", "modello": "YEALINK VOIP PHONE SIP-T23G", "ubicazione": "Chieti", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "VoIP Phone Chieti", "destinazione": "Chieti", "rda": "RDA: 3.100079e+09 | OdA: 8.000164e+09", "foto_url": ""}
]

LICENZE_INIZIALI = [
    {"seriale_macchina": "BK33BXX24203M4", "nome_software": "Microsoft Office", "tipologia": "Produttività", "tipo_licenza": "Licenza Account", "modello_macchina": "SURFACE PRO 10 for Business", "locazione": "Firenze", "account": "Demo Firenze", "password": "Marketing2025", "note": "Postazione Showroom Firenze", "fonte": "OdA 8000308445"},
    {"seriale_macchina": "012398457153", "nome_software": "Microsoft Office Pro", "tipologia": "Produttività", "tipo_licenza": "Licenza Account", "modello_macchina": "Microsoft Surface Pro 10 for Business", "locazione": "Laurentina", "account": "AdminSurface", "password": "Surface2025!", "note": "Licenza associata a Surface Pro", "fonte": "OdA 8000308445"},
    {"seriale_macchina": "GLOBALE", "nome_software": "SOFTWARE MC_linX (Piattaforma Gateway)", "tipologia": "Piattaforma / Gateway MCX", "tipo_licenza": "Licenza Globale Showroom", "modello_macchina": "Infrastruttura di Rete", "locazione": "Showroom", "account": "Admin", "password": "", "note": "Piattaforma server/gateway", "fonte": "Showroom Network"},
    {"seriale_macchina": "GLOBALE", "nome_software": "Microsoft Office Professional Plus", "tipologia": "Produttività", "tipo_licenza": "Licenza Globale Showroom", "modello_macchina": "Varie Postazioni Showroom", "locazione": "Showroom", "account": "Showroom Admin", "password": "Office2025!", "note": "Pacchetto Office condiviso Showroom", "fonte": "OdA 8000308445"}
]

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS inventario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cespite TEXT, seriale TEXT, modello TEXT, ubicazione TEXT, ultima_rilevazione TEXT,
            utente TEXT, password TEXT, os TEXT, specifiche TEXT, destinazione TEXT, rda TEXT, foto_url TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS licenze (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seriale_macchina TEXT, nome_software TEXT, tipologia TEXT, tipo_licenza TEXT,
            modello_macchina TEXT, locazione TEXT, account TEXT, password TEXT, note TEXT, fonte TEXT
        )
    """)
    conn.commit()

    # Popola le licenze iniziali se la tabella è vuota
    c.execute("SELECT COUNT(*) FROM licenze")
    if c.fetchone()[0] == 0:
        for d in LICENZE_INIZIALI:
            c.execute("""
                INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (d["seriale_macchina"], d["nome_software"], d["tipologia"], d["tipo_licenza"], d["modello_macchina"], d["locazione"], d["account"], d["password"], d["note"], d["fonte"]))
        conn.commit()

    # Popola l'inventario se la tabella è vuota
    c.execute("SELECT COUNT(*) FROM inventario")
    if c.fetchone()[0] == 0:
        for a in DISPOSITIVI_INIZIALI:
            c.execute("""
                INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (a.get("cespite"), a.get("seriale"), a.get("modello"), a.get("ubicazione"), a.get("ultima_rilevazione"), a.get("utente"), a.get("password"), a.get("os"), a.get("specifiche"), a.get("destinazione"), a.get("rda"), a.get("foto_url")))
        conn.commit()
    conn.close()

init_db()

class AssetModel(BaseModel):
    id: Optional[int] = None
    cespite: Optional[str] = ""
    seriale: Optional[str] = ""
    modello: str
    ubicazione: Optional[str] = ""
    ultima_rilevazione: Optional[str] = ""
    utente: Optional[str] = ""
    password: Optional[str] = ""
    os: Optional[str] = ""
    specifiche: Optional[str] = ""
    destinazione: Optional[str] = ""
    rda: Optional[str] = ""
    foto_url: Optional[str] = ""

class LicenzaModel(BaseModel):
    id: Optional[int] = None
    seriale_macchina: str
    nome_software: str
    tipologia: Optional[str] = ""
    tipo_licenza: Optional[str] = ""
    modello_macchina: Optional[str] = ""
    locazione: Optional[str] = ""
    account: Optional[str] = ""
    password: Optional[str] = ""
    note: Optional[str] = ""
    fonte: Optional[str] = ""

class ExportIdsModel(BaseModel):
    ids: List[int]

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/cerca")
def cerca(testo: str = ""):
    conn = get_db()
    c = conn.cursor()
    query = "SELECT * FROM inventario WHERE cespite LIKE ? OR seriale LIKE ? OR modello LIKE ? OR ubicazione LIKE ? OR utente LIKE ? ORDER BY id ASC"
    param = f"%{testo}%"
    rows = c.execute(query, (param, param, param, param, param)).fetchall()
    
    res = []
    for r in rows:
        item = dict(r)
        lic_rows = c.execute("SELECT * FROM licenze WHERE TRIM(UPPER(seriale_macchina)) = TRIM(UPPER(?))", (item["seriale"],)).fetchall()
        item["licenze"] = [dict(lr) for lr in lic_rows]
        res.append(item)
        
    conn.close()
    return res

@app.get("/piattaforme_globali")
def piattaforme_globali():
    conn = get_db()
    c = conn.cursor()
    rows = c.execute("SELECT * FROM licenze WHERE TRIM(UPPER(seriale_macchina)) = 'GLOBALE'").fetchall()
    res = [dict(r) for r in rows]
    conn.close()
    return res

@app.post("/esporta_excel")
def esporta_excel(data: ExportIdsModel):
    conn = get_db()
    c = conn.cursor()
    if not data.ids:
        rows = c.execute("SELECT * FROM inventario ORDER BY id ASC").fetchall()
    else:
        placeholders = ','.join(['?'] * len(data.ids))
        rows = c.execute(f"SELECT * FROM inventario WHERE id IN ({placeholders}) ORDER BY id ASC", data.ids).fetchall()
    conn.close()
    lista_dati = [{"ID": r["id"], "Cespite": r["cespite"], "Seriale": r["seriale"], "Modello": r["modello"], "Ubicazione": r["ubicazione"], "Specifiche": r["specifiche"]} for r in rows]
    df = pd.DataFrame(lista_dati)
    csv_data = df.to_csv(index=False, sep=';', encoding='utf-8-sig')
    return Response(content=csv_data, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=inventario_selezionato.csv"})

@app.post("/salva")
def salva(asset: AssetModel, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    if auth_user != ADMIN_USER or auth_pass != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Non autorizzato")
    conn = get_db()
    c = conn.cursor()
    if asset.id:
        c.execute("""
            UPDATE inventario SET cespite=?, seriale=?, modello=?, ubicazione=?, ultima_rilevazione=?,
            utente=?, password=?, os=?, specifiche=?, destinazione=?, rda=?, foto_url=? WHERE id=?
        """, (asset.cespite, asset.seriale, asset.modello, asset.ubicazione, asset.ultima_rilevazione,
              asset.utente, asset.password, asset.os, asset.specifiche, asset.destinazione, asset.rda, asset.foto_url, asset.id))
    else:
        c.execute("""
            INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (asset.cespite, asset.seriale, asset.modello, asset.ubicazione, asset.ultima_rilevazione,
              asset.utente, asset.password, asset.os, asset.specifiche, asset.destinazione, asset.rda, asset.foto_url))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.delete("/elimina/{asset_id}")
def elimina(asset_id: int, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    if auth_user != ADMIN_USER or auth_pass != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Non autorizzato")
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM inventario WHERE id=?", (asset_id,))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.post("/salva_licenza")
def salva_licenza(licenza: LicenzaModel, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    if auth_user != ADMIN_USER or auth_pass != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Non autorizzato")
    conn = get_db()
    c = conn.cursor()
    if licenza.id:
        c.execute("""
            UPDATE licenze SET seriale_macchina=?, nome_software=?, tipologia=?, tipo_licenza=?,
            account=?, password=?, note=?, fonte=? WHERE id=?
        """, (licenza.seriale_macchina, licenza.nome_software, licenza.tipologia, licenza.tipo_licenza,
              licenza.account, licenza.password, licenza.note, licenza.fonte, licenza.id))
    else:
        c.execute("""
            INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, account, password, note, fonte)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (licenza.seriale_macchina, licenza.nome_software, licenza.tipologia, licenza.tipo_licenza,
              licenza.account, licenza.password, licenza.note, licenza.fonte))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.delete("/elimina_licenza/{licenza_id}")
def elimina_licenza(licenza_id: int, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    if auth_user != ADMIN_USER or auth_pass != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Non autorizzato")
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM licenze WHERE id=?", (licenza_id,))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.post("/upload_foto")
async def upload_foto(file: UploadFile = File(...), auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    if auth_user != ADMIN_USER or auth_pass != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Non autorizzato")
    file_path = os.path.join(IMG_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    return {"url": f"/immagini/{file.filename}"}
