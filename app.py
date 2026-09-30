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

CATALOGO_ASSET_INIZIALI = [
    {
        "cespite": "8031000001",
        "seriale": "CZC4027KWK",
        "modello": "HP Workstation Z2 Desktop (Z2 mini G9)",
        "ubicazione": "MAGAZZINO LAURENTINA",
        "ultima_rilevazione": "29/09/2026 16:57",
        "utente": "Service 02",
        "password": "Leonardo.1",
        "os": "Win 11 Pro 23H2",
        "specifiche": "i7-13700, 32GB RAM, SSD 477GB, nVidia T1000 8GB",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Note Andrea",
        "foto_url": "/immagini/hp workstation z2.jpg"
    },
    {
        "cespite": "DIR0002",
        "seriale": "CZC4027KWJ",
        "modello": "HP Workstation Z2 Desktop (2/3)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Local Admin",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro 23H2",
        "specifiche": "Workstation CAD/Demo",
        "destinazione": "Showroom Roma",
        "rda": "RDA-SHOWROOM",
        "foto_url": "/immagini/hp workstation z2.jpg"
    },
    {
        "cespite": "DIR0003",
        "seriale": "CZC3118DC4",
        "modello": "HP Workstation Z2 Desktop (3/3)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Local Admin",
        "password": "Leonardo.1",
        "os": "Windows 10 Pro / Enterprise",
        "specifiche": "Workstation Demo",
        "destinazione": "Showroom Roma",
        "rda": "RDA-SHOWROOM",
        "foto_url": "/immagini/hp workstation z2.jpg"
    },
    {
        "cespite": "DIR0004",
        "seriale": "CZC4317KVK",
        "modello": "HP Workstation Z4 G5 minitower (1/2)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Local Admin",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro Workstation 23H2",
        "specifiche": "High-end compute node",
        "destinazione": "Showroom Roma",
        "rda": "RDA-LEONARDO-2026",
        "foto_url": "/immagini/hp workstation z4 g5.jpg"
    },
    {
        "cespite": "DIR0005",
        "seriale": "CZC4317KVJ",
        "modello": "HP Workstation Z4 G5 minitower (2/2)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Local Admin",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro Workstation 23H2",
        "specifiche": "High-end compute node",
        "destinazione": "Showroom Roma",
        "rda": "RDA-LEONARDO-2026",
        "foto_url": "/immagini/hp workstation z4 g5.jpg"
    },
    {
        "cespite": "DIR0006",
        "seriale": "8CC4102W27",
        "modello": "HP Pro Mini 400 G9 (Unità 1)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 1",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro",
        "specifiche": "Postazione mobile ICE",
        "destinazione": "Postazione mobile evento ICE Siracusa",
        "rda": "RDA-EVENTI",
        "foto_url": "/immagini/hp pro mini 400 g9.jpg"
    },
    {
        "cespite": "DIR0007",
        "seriale": "8CC4102W28",
        "modello": "HP Pro Mini 400 G9 (Unità 2)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 2",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro",
        "specifiche": "Postazione mobile ICE",
        "destinazione": "Postazione mobile evento ICE Siracusa",
        "rda": "RDA-EVENTI",
        "foto_url": "/immagini/hp pro mini 400 g9.jpg"
    },
    {
        "cespite": "DIR0008",
        "seriale": "HYQMF64",
        "modello": "Notebook Dell Alienware M16 R2",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Alienware",
        "password": "Leonardo.1",
        "os": "Windows 11",
        "specifiche": "Intel Core Ultra 9, RTX 4070, 32GB RAM",
        "destinazione": "Gaming Workstation Demo",
        "rda": "RDA-LEONARDO-2026",
        "foto_url": "/immagini/dell alienware m16 r2.jpg"
    },
    {
        "cespite": "DIR0009",
        "seriale": "00031",
        "modello": "Tactical Table (Tavolo Tattico Touch)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "tactical",
        "password": "-",
        "os": "Windows 11 Pro",
        "specifiche": "Schermo multi-touch 55 pollici interattivo",
        "destinazione": "Showroom Roma",
        "rda": "RDA-TACTICAL",
        "foto_url": "/immagini/Tactical Table.jpg"
    },
    {
        "cespite": "DIR0010",
        "seriale": "RBMRCG006602FJC",
        "modello": "ASUS Mini PC PN64-E1-B",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Operator 1",
        "password": "-",
        "os": "Windows 11 Pro",
        "specifiche": "Mini PC Mission Critical",
        "destinazione": "Postazione dimostrativa servizi MCX",
        "rda": "RDA-MCX",
        "foto_url": ""
    },
    {
        "cespite": "DIR0011",
        "seriale": "RBMRCG006527BU8",
        "modello": "ASUS Mini PC PN64-E1",
        "ubicazione": "Chieti (Showroom)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "User",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Mini PC Showroom",
        "destinazione": "Showroom Chieti",
        "rda": "RDA-CHIETI",
        "foto_url": ""
    },
    {
        "cespite": "DIR0012",
        "seriale": "BTDN838003V5",
        "modello": "Intel NUC kit",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Dispatcher",
        "password": "-",
        "os": "Windows 11 Pro",
        "specifiche": "Console Dispatcher Centrale Radio/IP",
        "destinazione": "Showroom Roma",
        "rda": "RDA-MCCR",
        "foto_url": ""
    },
    {
        "cespite": "DIR0013",
        "seriale": "S3ARAC001903P8B",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 1/5)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Core i7 13th gen, 16GB RAM",
        "destinazione": "Showroom Roma / Cyber Solution Client",
        "rda": "RDA-SHOWROOM",
        "foto_url": ""
    },
    {
        "cespite": "DIR0014",
        "seriale": "S3ARAC001885RJN",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 2/5)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "User",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Core i7 13th gen, 16GB RAM",
        "destinazione": "Showroom Roma",
        "rda": "RDA-SHOWROOM",
        "foto_url": ""
    },
    {
        "cespite": "DIR0015",
        "seriale": "S3ARAC00190079F",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 3/5)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "User",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Core i7 13th gen, 16GB RAM",
        "destinazione": "Showroom Roma",
        "rda": "RDA-SHOWROOM",
        "foto_url": ""
    },
    {
        "cespite": "DIR0016",
        "seriale": "S3ARAC001875R6J",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 4/5)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "User",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Core i7 13th gen, 16GB RAM",
        "destinazione": "Showroom Roma",
        "rda": "RDA-SHOWROOM",
        "foto_url": ""
    },
    {
        "cespite": "DIR0017",
        "seriale": "S3ARAC001904CBX",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 5/5)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "User",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Core i7 13th gen, 16GB RAM",
        "destinazione": "Showroom Roma",
        "rda": "RDA-SHOWROOM",
        "foto_url": ""
    }
]

LICENZE_APPLICATIVE = [
    {
        "software": "Microsoft Office",
        "tipologia": "Produttività / Office Suite",
        "licenza": "Licenza Account Microsoft Office (demoelettra1234@gmail.com)",
        "modello": "HP Pro Mini 400 G9 (Unità 1)",
        "seriale": "8CC4102W27",
        "locazione": "Siracusa (Evento ICE)",
        "account": "Demo 1 (demoelettra1234@gmail.com)",
        "pwd": "Marketing2025 (in vigore dal 28/05/2025)",
        "note": "Postazione mobile configurata per evento ICE / Siracusa",
        "fonte": "Note Tecniche Andrea"
    },
    {
        "software": "Microsoft Office",
        "tipologia": "Produttività / Office Suite",
        "licenza": "Licenza Account Microsoft Office (demoelettra1234@gmail.com)",
        "modello": "HP Pro Mini 400 G9 (Unità 2)",
        "seriale": "8CC4102W28",
        "locazione": "Siracusa (Evento ICE)",
        "account": "Demo 2 (demoelettra1234@gmail.com)",
        "pwd": "Marketing2025 (in vigore dal 28/05/2025)",
        "note": "Postazione mobile configurata per evento ICE / Siracusa",
        "fonte": "Note Tecniche Andrea"
    },
    {
        "software": "Scudo Cyber",
        "tipologia": "Sicurezza / Endpoint Security",
        "licenza": "Licenza Proprietaria Leonardo Cyber Security",
        "modello": "HP Pro Mini 400 G9 (Unità 1)",
        "seriale": "8CC4102W27",
        "locazione": "Siracusa (Evento ICE)",
        "account": "Demo 1",
        "pwd": "N/A (Servizio gestito)",
        "note": "Protezione e sicurezza per postazione dimostrativa",
        "fonte": "Note Tecniche Andrea"
    },
    {
        "software": "Scudo Cyber",
        "tipologia": "Sicurezza / Endpoint Security",
        "licenza": "Licenza Proprietaria Leonardo Cyber Security",
        "modello": "HP Pro Mini 400 G9 (Unità 2)",
        "seriale": "8CC4102W28",
        "locazione": "Siracusa (Evento ICE)",
        "account": "Demo 2",
        "pwd": "N/A (Servizio gestito)",
        "note": "Protezione e sicurezza per postazione dimostrativa",
        "fonte": "Note Tecniche Andrea"
    },
    {
        "software": "CyberSolution + Codex",
        "tipologia": "Suite Dimostrativa / Cyber",
        "licenza": "Licenza Suite CyberSolution / Codex",
        "modello": "HP Z2 SFF G9 Workstation",
        "seriale": "CZC4027KWK",
        "locazione": "Roma",
        "account": "Service 02",
        "pwd": "Leonardo.1",
        "note": "Postazione Cybertech 2024 (No Office, No Wi-Fi)",
        "fonte": "Packing List CYBER / Note Andrea"
    },
    {
        "software": "Cyber Solution (Client)",
        "tipologia": "Applicativo / Client Cyber",
        "licenza": "Licenza Client Cyber Solution",
        "modello": "ASUS NUC 13 i7 (NUC13ANH)",
        "seriale": "S3ARAC001903P8B",
        "locazione": "Roma",
        "account": "Demo",
        "pwd": "-",
        "note": "Client per dimostrazioni Cyber Solution",
        "fonte": "Showroom Roma / Note Andrea"
    },
    {
        "software": "GenesiX Client",
        "tipologia": "Piattaforma C2 / Simulazione",
        "licenza": "Licenza GenesiX Client / Leonardo",
        "modello": "Tactical Table (Tavolo Tattico Touch)",
        "seriale": "00031",
        "locazione": "Roma",
        "account": "tactical",
        "pwd": "-",
        "note": "Applicativo di controllo tattico interattivo",
        "fonte": "Showroom Roma / Note Andrea"
    },
    {
        "software": "MCX Client (Mission Critical Services)",
        "tipologia": "Comunicazioni Critiche / MCPTT",
        "licenza": "Licenza Client MCX Leonardo",
        "modello": "ASUS Mini PC PN64-E1-B",
        "seriale": "RBMRCG006602FJC",
        "locazione": "Roma",
        "account": "Operator 1",
        "pwd": "-",
        "note": "Postazione dimostrativa servizi MCX / Push-to-Talk",
        "fonte": "Showroom Roma / Note Andrea"
    },
    {
        "software": "Dispatcher MCCR",
        "tipologia": "Centrale Operativa / Dispatching",
        "licenza": "Licenza Dispatcher MCCR Leonardo",
        "modello": "Intel NUC kit",
        "seriale": "BTDN838003V5",
        "locazione": "Roma",
        "account": "Dispatcher",
        "pwd": "-",
        "note": "Console operatore per dispatching comunicazioni radio/IP",
        "fonte": "Showroom Roma / Note Andrea"
    }
]

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def assicura_dati():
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
    
    # Se mancano beni nell'inventario, inseriscili al volo
    c.execute("SELECT COUNT(*) FROM inventario")
    if c.fetchone()[0] == 0:
        for a in CATALOGO_ASSET_INIZIALI:
            c.execute("""
                INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                a["cespite"], a["seriale"], a["modello"], a["ubicazione"], a["ultima_rilevazione"],
                a["utente"], a["password"], a["os"], a["specifiche"], a["destinazione"], a["rda"], a["foto_url"]
            ))

    # Allinea le licenze applicative
    c.execute("SELECT COUNT(*) FROM licenze")
    if c.fetchone()[0] == 0:
        for d in LICENZE_APPLICATIVE:
            c.execute("""
                INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                d["seriale"].strip(), d["software"], d["tipologia"], d["licenza"], d["modello"], d["locazione"], d["account"], d["pwd"], d["note"], d["fonte"]
            ))

    conn.commit()
    conn.close()

# Eseguiamo all'avvio
assicura_dati()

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

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/cerca")
def cerca(testo: str = ""):
    assicura_dati()  # Garantisce il popolamento a ogni chiamata se vuoto
    conn = get_db()
    c = conn.cursor()
    query = """
        SELECT * FROM inventario
        WHERE cespite LIKE ? OR seriale LIKE ? OR modello LIKE ? OR ubicazione LIKE ? OR utente LIKE ?
        ORDER BY id DESC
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
                "SELECT * FROM licenze WHERE TRIM(UPPER(seriale_macchina)) = TRIM(UPPER(?))", 
                (ser,)
            ).fetchall()
            licenze = [dict(lr) for lr in lic_rows]
        item["licenze"] = licenze
        risultati.append(item)
    conn.close()
    return risultati

@app.get("/prossimo_cespite")
def prossimo_cespite():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT cespite FROM inventario WHERE cespite LIKE 'DIR%'")
    rows = c.fetchall()
    conn.close()
    numeri = []
    for r in rows:
        val = r["cespite"] or ""
        num_str = "".join(filter(str.isdigit, val))
        if num_str:
            numeri.append(int(num_str))
    max_num = max(numeri) if numeri else 0
    return {"prossimo_cespite": f"DIR{max_num + 1:04d}"}

@app.post("/salva")
def salva(asset: AssetModel, auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    verifica_admin(auth_user, auth_pass)
    conn = get_db()
    c = conn.cursor()

    if asset.seriale and asset.seriale.strip():
        c.execute("SELECT id FROM inventario WHERE LOWER(TRIM(seriale)) = LOWER(TRIM(?)) AND id != ?", (asset.seriale.strip(), asset.id or -1))
        if c.fetchone():
            conn.close()
            raise HTTPException(status_code=409, detail="Seriale duplicato")

    if asset.cespite and asset.cespite.strip():
        c.execute("SELECT id FROM inventario WHERE LOWER(TRIM(cespite)) = LOWER(TRIM(?)) AND id != ?", (asset.cespite.strip(), asset.id or -1))
        if c.fetchone():
            conn.close()
            raise HTTPException(status_code=409, detail="Cespite duplicato")

    if asset.id:
        c.execute("""
            UPDATE inventario SET
                cespite=?, seriale=?, modello=?, ubicazione=?, ultima_rilevazione=?,
                utente=?, password=?, os=?, specifiche=?, destinazione=?, rda=?, foto_url=?
            WHERE id=?
        """, (
            asset.cespite.strip() if asset.cespite else "",
            asset.seriale.strip() if asset.seriale else "",
            asset.modello.strip(),
            asset.ubicazione.strip() if asset.ubicazione else "",
            asset.ultima_rilevazione,
            asset.utente.strip() if asset.utente else "",
            asset.password.strip() if asset.password else "",
            asset.os.strip() if asset.os else "",
            asset.specifiche.strip() if asset.specifiche else "",
            asset.destinazione.strip() if asset.destinazione else "",
            asset.rda.strip() if asset.rda else "",
            asset.foto_url.strip() if asset.foto_url else "",
            asset.id
        ))
    else:
        c.execute("""
            INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            asset.cespite.strip() if asset.cespite else "",
            asset.seriale.strip() if asset.seriale else "",
            asset.modello.strip(),
            asset.ubicazione.strip() if asset.ubicazione else "",
            asset.ultima_rilevazione,
            asset.utente.strip() if asset.utente else "",
            asset.password.strip() if asset.password else "",
            asset.os.strip() if asset.os else "",
            asset.specifiche.strip() if asset.specifiche else "",
            asset.destinazione.strip() if asset.destinazione else "",
            asset.rda.strip() if asset.rda else "",
            asset.foto_url.strip() if asset.foto_url else ""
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
    c.execute("""
        INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        licenza.seriale_macchina.strip(),
        licenza.nome_software.strip(),
        licenza.tipologia.strip(),
        licenza.tipo_licenza.strip(),
        licenza.modello_macchina.strip(),
        licenza.locazione.strip(),
        licenza.account.strip(),
        licenza.password.strip(),
        licenza.note.strip(),
        licenza.fonte.strip()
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
