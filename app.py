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

# Licenze applicative pure (ZERO Sistemi Operativi)
LICENZE_APPLICATIVE = [
    {
        "seriale_macchina": "8CC4102W27",
        "nome_software": "Microsoft Office",
        "tipologia": "Produttività / Office Suite",
        "tipo_licenza": "Licenza Account Microsoft Office (demoelettra1234@gmail.com)",
        "modello_macchina": "HP Pro Mini 400 G9 (Unità 1)",
        "locazione": "Siracusa (Evento ICE)",
        "account": "Demo 1 (demoelettra1234@gmail.com)",
        "password": "Marketing2025 (in vigore dal 28/05/2025; prec. DDRRoma1927)",
        "note": "Postazione mobile configurata per evento ICE / Siracusa",
        "fonte": "Note Tecniche Andrea"
    },
    {
        "seriale_macchina": "8CC4102W28",
        "nome_software": "Microsoft Office",
        "tipologia": "Produttività / Office Suite",
        "tipo_licenza": "Licenza Account Microsoft Office (demoelettra1234@gmail.com)",
        "modello_macchina": "HP Pro Mini 400 G9 (Unità 2)",
        "locazione": "Siracusa (Evento ICE)",
        "account": "Demo 2 (demoelettra1234@gmail.com)",
        "password": "Marketing2025 (in vigore dal 28/05/2025; prec. DDRRoma1927)",
        "note": "Postazione mobile configurata per evento ICE / Siracusa",
        "fonte": "Note Tecniche Andrea"
    },
    {
        "seriale_macchina": "8CC4102W27",
        "nome_software": "Scudo Cyber",
        "tipologia": "Sicurezza / Endpoint Security",
        "tipo_licenza": "Licenza Proprietaria Leonardo Cyber Security",
        "modello_macchina": "HP Pro Mini 400 G9 (Unità 1)",
        "locazione": "Siracusa (Evento ICE)",
        "account": "Demo 1",
        "password": "N/A (Servizio di sicurezza gestito)",
        "note": "Protezione e sicurezza per postazione dimostrativa",
        "fonte": "Note Tecniche Andrea"
    },
    {
        "seriale_macchina": "8CC4102W28",
        "nome_software": "Scudo Cyber",
        "tipologia": "Sicurezza / Endpoint Security",
        "tipo_licenza": "Licenza Proprietaria Leonardo Cyber Security",
        "modello_macchina": "HP Pro Mini 400 G9 (Unità 2)",
        "locazione": "Siracusa (Evento ICE)",
        "account": "Demo 2",
        "password": "N/A (Servizio di sicurezza gestito)",
        "note": "Protezione e sicurezza per postazione dimostrativa",
        "fonte": "Note Tecniche Andrea"
    },
    {
        "seriale_macchina": "CZC4027KWK",
        "nome_software": "CyberSolution + Codex",
        "tipologia": "Suite Dimostrativa / Cyber",
        "tipo_licenza": "Licenza Suite CyberSolution / Codex",
        "modello_macchina": "HP Z2 SFF G9 Workstation",
        "locazione": "Roma",
        "account": "Service 02",
        "password": "Leonardo.1",
        "note": "Postazione Cybertech 2024 (No Office, No Wi-Fi)",
        "fonte": "Packing List CYBER / Note Andrea"
    },
    {
        "seriale_macchina": "S3ARAC001903P8B",
        "nome_software": "Cyber Solution (Client)",
        "tipologia": "Applicativo Client / Cyber",
        "tipo_licenza": "Licenza Client Cyber Solution",
        "modello_macchina": "ASUS NUC 13 i7 (NUC13ANH)",
        "locazione": "Roma",
        "account": "DemoRM03",
        "password": "Leonardo.1",
        "note": "Cybertech 2025 (set-ott 2025)",
        "fonte": "Packing List CYBER / Note Andrea"
    },
    {
        "seriale_macchina": "00031",
        "nome_software": "GenesiX Client",
        "tipologia": "Applicativo Tattico Touchscreen",
        "tipo_licenza": "Licenza Client Piattaforma GenesiX",
        "modello_macchina": "Tactical Table (Tavolo Tattico Touch)",
        "locazione": "Roma",
        "account": "GenesiX Client",
        "password": "N/A (Autologin / Client dedicato)",
        "note": "Software client dimostrativo per tavolo tattico GenesiX",
        "fonte": "Packing List CYBER"
    },
    {
        "seriale_macchina": "RBMRCG006602FJC",
        "nome_software": "MCX Client (Mission Critical Services)",
        "tipologia": "Comunicazioni Mission-Critical",
        "tipo_licenza": "Licenza Client MCX / MCPTT",
        "modello_macchina": "ASUS Mini PC PN64-E1-B",
        "locazione": "Roma",
        "account": "MCX Client",
        "password": "",
        "note": "Client per servizi voce/video mission critical on cloud",
        "fonte": "Packing List CYBER"
    },
    {
        "seriale_macchina": "BTDN838003V5",
        "nome_software": "Dispatcher MCCR",
        "tipologia": "Centrale Operativa Radio",
        "tipo_licenza": "Licenza Centrale di Controllo Dispatcher MCCR",
        "modello_macchina": "Intel NUC kit",
        "locazione": "Roma",
        "account": "Dispatcher MCCR",
        "password": "",
        "note": "Postazione di dispacciamento e controllo reti radio",
        "fonte": "Packing List CYBER"
    }
]

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    # Crea la tabella inventario SOLO SE NON ESISTE (non cancella nulla)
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
    # Crea la tabella licenze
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

    # Ricarica solo le licenze software senza MAI toccare inventario
    c.execute("DELETE FROM licenze")
    for d in LICENZE_APPLICATIVE:
        c.execute("""
            INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            d["seriale_macchina"].strip(), d["nome_software"], d["tipologia"], d["tipo_licenza"],
            d["modello_macchina"], d["locazione"], d["account"], d["password"], d["note"], d["fonte"]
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

@app.get("/")
def home():
    return FileResponse("index.html")

# Cerca immagini sia nella cartella root che in /immagini
@app.get("/{nome_file:path}")
def servi_file_statici(nome_file: str):
    if os.path.exists(nome_file):
        return FileResponse(nome_file)
    p_img = os.path.join(IMG_DIR, nome_file)
    if os.path.exists(p_img):
        return FileResponse(p_img)
    raise HTTPException(status_code=404)

@app.get("/cerca")
def cerca(testo: str = ""):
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
