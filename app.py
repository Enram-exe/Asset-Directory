import os
import io
import csv
from fastapi import FastAPI, HTTPException, Header, UploadFile, File
from fastapi.responses import Response, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
import sqlite3
import pandas as pd

app = FastAPI()

# Percorso sicuro per il DB sul server Render
DB_PATH = "inventario.db"
IMG_DIR = "immagini"
os.makedirs(IMG_DIR, exist_ok=True)
app.mount("/immagini", StaticFiles(directory=IMG_DIR), name="immagini")

ADMIN_USER = "Terminee"
ADMIN_PASS = "Eli0105!"

DISPOSITIVI_INIZIALI = [
    {"cespite": "8031000000", "seriale": "CZC4317KVK", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "RDA: 3100139811 | OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    {"cespite": "CONSUMO-455", "seriale": "N/A-455", "modello": "Adattatore Wifi Hmlet (Unità 1)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Materiale consumo", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": ""},
    {"cespite": "DIR0067", "seriale": "36120-0052930", "modello": "aAm4000 AC Adapter", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "-", "password": "-", "os": "-", "specifiche": "Alimentatore AC/DC", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/PROMEC Power Supply 12 V.jpg"}
]

LICENZE_INIZIALI = [
    {"seriale_macchina": "012398457153", "nome_software": "Microsoft Office Pro", "tipologia": "Produttività", "tipo_licenza": "Licenza Account", "modello_macchina": "Microsoft Surface Pro 10 for Business", "locazione": "Laurentina", "account": "AdminSurface", "password": "Surface2025!", "note": "Licenza associata a Surface Pro", "fonte": "OdA 8000308445"}
]

def get_db():
    conn = sqlite3.connect(DB_PATH)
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

    # Inserisce i dati iniziali solo se il DB è completamente vuoto
    c.execute("SELECT COUNT(*) FROM inventario")
    if c.fetchone()[0] == 0:
        for a in DISPOSITIVI_INIZIALI:
            c.execute("""
                INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (a.get("cespite"), a.get("seriale"), a.get("modello"), a.get("ubicazione"), a.get("ultima_rilevazione"), a.get("utente"), a.get("password"), a.get("os"), a.get("specifiche"), a.get("destinazione"), a.get("rda"), a.get("foto_url")))
        conn.commit()

    c.execute("SELECT COUNT(*) FROM licenze")
    if c.fetchone()[0] == 0:
        for d in LICENZE_INIZIALI:
            c.execute("""
                INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (d["seriale_macchina"], d["nome_software"], d["tipologia"], d["tipo_licenza"], d["modello_macchina"], d["locazione"], d["account"], d["password"], d["note"], d["fonte"]))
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

@app.get("/")
def home():
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())
    return "File index.html non trovato."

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

@app.post("/upload_foto")
async def upload_foto(file: UploadFile = File(...), auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    if auth_user != ADMIN_USER or auth_pass != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Non autorizzato")
    file_path = os.path.join(IMG_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    return {"url": f"/immagini/{file.filename}"}
