import os
import sqlite3
from fastapi import FastAPI, HTTPException, Header, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

DB_NAME = "inventario.db"
IMG_DIR = "immagini"
os.makedirs(IMG_DIR, exist_ok=True)
app.mount("/immagini", StaticFiles(directory=IMG_DIR), name="immagini")

ADMIN_USER = "Terminee"
ADMIN_PASS = "Eli0105!"

TUTTI_I_DISPOSITIVI = [
    # Sede Laurentina / Roma
    {"cespite": "8031000000", "seriale": "CZC4317KVK", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    
    # Sede Firenze (Estratte da Master DB Firenze)
    {"cespite": "CAPEX-01", "seriale": "20NFJRAN62A7D68C", "modello": "Grandstream GXV-3470", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "Showroom", "password": "/", "os": "Android", "specifiche": "IP Video Phone", "destinazione": "TB EXPO Firenze", "rda": "OdA: 8000278091", "foto_url": "/Grandstream GXV-3470.jpg"},
    {"cespite": "CAPEX-02", "seriale": "20NFJRAN62A7D4EC", "modello": "Grandstream GXV-3480", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "Showroom", "password": "/", "os": "Android", "specifiche": "IP Video Phone", "destinazione": "TB EXPO Firenze", "rda": "OdA: 8000278091", "foto_url": "/Grandstream GXV-3480.jpg"},
    {"cespite": "CONSUMO-438", "seriale": "N/A-438", "modello": "VERBATIM SHARE MY SCREEN USB-C", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "/", "os": "/", "specifiche": "Materiale consumo dimostrativo", "destinazione": "TB EXPO Firenze", "rda": "OdA: 8000297495", "foto_url": "/Cavo adattatore da Display Port a HDMI 4.webp"},
    {"cespite": "CONSUMO-440", "seriale": "RBM", "modello": "ASUS MINI PC PN64-bb7004MDE", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Mini PC Showroom", "destinazione": "TB EXPO Firenze", "rda": "OdA: 8000297495", "foto_url": "/ASUS MINI PC PN64-bb7004MDE.jpg"},
    {"cespite": "CAPEX N.", "seriale": "0E36D8K242436P", "modello": "SURFACE PRO COVERS", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "/", "os": "/", "specifiche": "Cover protettive Surface Pro", "destinazione": "TB EXPO Firenze", "rda": "OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 4.png"},
    {"cespite": "CAPEX N.", "seriale": "BK33BXX24203M4", "modello": "SURFACE PRO 10 for Business", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Tablet aziendale", "destinazione": "TB EXPO Firenze", "rda": "OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 10 for Business.jpg"},
    {"cespite": "CONSUMO-455", "seriale": "N/A-455", "modello": "Adattatore Wifi Hmlet", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Materiale di consumo dimostrativo", "destinazione": "Showroom Firenze", "rda": "OdA: 8000309116", "foto_url": ""},
    {"cespite": "CONSUMO-462", "seriale": "N/A-462", "modello": "SSD M2 Portable Kingstone", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Storage portatile consumo", "destinazione": "Showroom Firenze", "rda": "OdA: 8000309116", "foto_url": ""},
    {"cespite": "CAPEX-478", "seriale": "N/A-478", "modello": "HP Z2 Mini G9 P IDS", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Mini Workstation", "destinazione": "Showroom Firenze", "rda": "OdA: 8000308171", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "CAPEX-481", "seriale": "S01-30070508-9", "modello": "Cassa Bluetooth Sony", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Cassa audio portatile", "destinazione": "Showroom Firenze", "rda": "OdA: 8000337070", "foto_url": "/Speaker Portatile Wireless Sony SRS-XB23.jpg"},
    {"cespite": "CAPEX-482", "seriale": "RFAY61EJ7DE", "modello": "Samsung Galaxy Buds3", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Auricolari wireless", "destinazione": "Showroom Firenze", "rda": "OdA: 8000337070", "foto_url": "/Samsung Galaxy Buds3.jpg"},
    {"cespite": "CAPEX-486", "seriale": "352681306874927", "modello": "Galaxy XCover6 Pro Ent. Edition", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Android", "specifiche": "Smartphone rugged", "destinazione": "Showroom Firenze", "rda": "OdA: 8000335764", "foto_url": "/Galaxy XCover6 Pro Ent. Edition.jpg"},
    {"cespite": "CONSUMO-492", "seriale": "N/A-492", "modello": "Asus Nuc 13 I7-1360P", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Mini PC Asus Nuc", "destinazione": "Showroom Firenze", "rda": "OdA: 8000335764", "foto_url": "/Asus Nuc 13 I7-1360P.jpg"}
]

LICENZE_APPLICATIVE = [
    {"seriale_macchina": "BK33BXX24203M4", "nome_software": "Microsoft Office", "tipologia": "Produttività", "tipo_licenza": "Licenza Account", "modello_macchina": "SURFACE PRO 10 for Business", "locazione": "Firenze", "account": "Demo Firenze", "password": "Marketing2025", "note": "Postazione Showroom Firenze", "fonte": "OdA 8000308445"},
    {"seriale_macchina": "GLOBALE", "nome_software": "SOFTWARE MC_linX (Piattaforma Gateway)", "tipologia": "Piattaforma / Gateway MCX", "tipo_licenza": "Licenza Globale Showroom", "modello_macchina": "Infrastruttura di Rete", "locazione": "Showroom", "account": "Admin", "password": "", "note": "Piattaforma server/gateway", "fonte": "Showroom Network"}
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
            cespite TEXT,
            seriale TEXT,
            modello TEXT,
            ubicazione TEXT,
            ultima_rilevazione TEXT,
            utente TEXT,
            password TEXT,
            os TEXT,
            specifiche TEXT,
            destinazione TEXT,
            rda TEXT,
            foto_url TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS licenze (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seriale_macchina TEXT,
            nome_software TEXT,
            tipologia TEXT,
            tipo_licenza TEXT,
            modello_macchina TEXT,
            locazione TEXT,
            account TEXT,
            password TEXT,
            note TEXT,
            fonte TEXT
        )
    """)
    conn.commit()

    for d in LICENZE_APPLICATIVE:
        existing = c.execute(
            "SELECT id FROM licenze WHERE TRIM(UPPER(nome_software)) = TRIM(UPPER(?)) AND TRIM(UPPER(seriale_macchina)) = TRIM(UPPER(?))",
            (d["nome_software"], d["seriale_macchina"])
        ).fetchone()
        if not existing:
            c.execute("""
                INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                d["seriale_macchina"].strip(), d["nome_software"], d["tipologia"], d["tipo_licenza"],
                d["modello_macchina"], d["locazione"], d["account"], d["password"], d["note"], d["fonte"]
            ))
    conn.commit()

    c.execute("SELECT COUNT(*) FROM inventario")
    if c.fetchone()[0] < len(TUTTI_I_DISPOSITIVI):
        c.execute("DELETE FROM inventario")
        for a in TUTTI_I_DISPOSITIVI:
            c.execute("""
                INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                a.get("cespite", ""), a.get("seriale", ""), a.get("modello", ""), a.get("ubicazione", ""),
                a.get("ultima_rilevazione", "01/10/2026"), a.get("utente", ""), a.get("password", ""),
                a.get("os", ""), a.get("specifiche", ""), a.get("destinazione", ""),
                a.get("rda", ""), a.get("foto_url", "")
            ))
        conn.commit()
    conn.close()

init_db()

def verifica_admin(auth_user: Optional[str], auth_pass: Optional[str]):
    if auth_user != ADMIN_USER or auth_pass != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Non autorizzato")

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

class AssegnaLicenzaModel(BaseModel):
    licenza_id: int
    seriale_esistente: str

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/cerca")
def cerca(testo: str = ""):
    conn = get_db()
    c = conn.cursor()
    query = """
        SELECT * FROM inventario
        WHERE cespite LIKE ? OR seriale LIKE ? OR modello LIKE ? OR ubicazione LIKE ? OR utente LIKE ?
        ORDER BY id ASC
    """
    param = f"%{testo}%"
    rows = c.execute(query, (param, param, param, param, param)).fetchall()
    
    risultati = []
    for r in rows:
        item = dict(r)
        ser = (item.get("seriale") or "").strip()
        licenze = []
        if ser:
            lic_rows = c.execute(
                "SELECT id, seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte FROM licenze WHERE TRIM(UPPER(seriale_macchina)) = TRIM(UPPER(?))", 
                (ser,)
            ).fetchall()
            licenze = [dict(lr) for lr in lic_rows]
        item["licenze"] = licenze
        risultati.append(item)
    conn.close()
    return risultati

@app.get("/piattaforme_globali")
def piattaforme_globali():
    conn = get_db()
    c = conn.cursor()
    rows = c.execute("SELECT id, seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte FROM licenze WHERE TRIM(UPPER(seriale_macchina)) = 'GLOBALE'").fetchall()
    res = [dict(r) for r in rows]
    conn.close()
    return res

@app.post("/assegna_licenza_esistente")
def assegna_licenza_esistente(data: AssegnaLicenzaModel, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    verifica_admin(auth_user, auth_pass)
    conn = get_db()
    c = conn.cursor()
    dev = c.execute("SELECT seriale FROM inventario WHERE TRIM(UPPER(seriale)) = TRIM(UPPER(?))", (data.seriale_esistente,)).fetchone()
    if not dev:
        conn.close()
        raise HTTPException(status_code=404, detail="Seriale dispositivo non trovato in inventario")
    c.execute("UPDATE licenze SET seriale_macchina = ? WHERE id = ?", (data.seriale_esistente.strip(), data.licenza_id))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.get("/prossimo_cespite")
def prossimo_cespite():
    return {"prossimo_cespite": "CAPEX-NUOVO"}

@app.post("/salva")
def salva(asset: AssetModel, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    verifica_admin(auth_user, auth_pass)
    conn = get_db()
    c = conn.cursor()
    if asset.id:
        c.execute("""
            UPDATE inventario SET
                cespite=?, seriale=?, modello=?, ubicazione=?, ultima_rilevazione=?,
                utente=?, password=?, os=?, specifiche=?, destinazione=?, rda=?, foto_url=?
            WHERE id=?
        """, (
            asset.cespite, asset.seriale, asset.modello, asset.ubicazione, asset.ultima_rilevazione,
            asset.utente, asset.password, asset.os, asset.specifiche, asset.destinazione, asset.rda, asset.foto_url, asset.id
        ))
    else:
        c.execute("""
            INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            asset.cespite, asset.seriale, asset.modello, asset.ubicazione, asset.ultima_rilevazione,
            asset.utente, asset.password, asset.os, asset.specifiche, asset.destinazione, asset.rda, asset.foto_url
        ))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.delete("/elimina/{asset_id}")
def elimina(asset_id: int, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    verifica_admin(auth_user, auth_pass)
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM inventario WHERE id=?", (asset_id,))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.post("/salva_licenza")
def salva_licenza(licenza: LicenzaModel, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    verifica_admin(auth_user, auth_pass)
    conn = get_db()
    c = conn.cursor()
    if licenza.id:
        c.execute("""
            UPDATE licenze SET
                seriale_macchina=?, nome_software=?, tipologia=?, tipo_licenza=?,
                modello_macchina=?, locazione=?, account=?, password=?, note=?, fonte=?
            WHERE id=?
        """, (
            licenza.seriale_macchina, licenza.nome_software, licenza.tipologia, licenza.tipo_licenza,
            licenza.modello_macchina, licenza.locazione, licenza.account, licenza.password, licenza.note, licenza.fonte, licenza.id
        ))
    else:
        c.execute("""
            INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            licenza.seriale_macchina, licenza.nome_software, licenza.tipologia, licenza.tipo_licenza,
            licenza.modello_macchina, licenza.locazione, licenza.account, licenza.password, licenza.note, licenza.fonte
        ))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.delete("/elimina_licenza/{licenza_id}")
def elimina_licenza(licenza_id: int, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    verifica_admin(auth_user, auth_pass)
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM licenze WHERE id=?", (licenza_id,))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.post("/upload_foto")
async def upload_foto(file: UploadFile = File(...), auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    verifica_admin(auth_user, auth_pass)
    file_path = os.path.join(IMG_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    return {"url": f"/immagini/{file.filename}"}
