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

# Dati completi dal censimento Excel
DATI_CENSIMENTO = [
    {"software": "Microsoft Office", "tipologia": "Produttività / Office Suite", "licenza": "Licenza Account Microsoft Office (demoelettra1234@gmail.com)", "modello": "HP Pro Mini 400 G9 (Unità 1)", "seriale": "8CC4102W27", "locazione": "Siracusa (Evento ICE)", "account": "Demo 1 (demoelettra1234@gmail.com)", "pwd": "Marketing2025 (in vigore dal 28/05/2025)", "note": "Postazione mobile configurata per evento ICE / Siracusa", "fonte": "Note Tecniche Andrea"},
    {"software": "Microsoft Office", "tipologia": "Produttività / Office Suite", "licenza": "Licenza Account Microsoft Office (demoelettra1234@gmail.com)", "modello": "HP Pro Mini 400 G9 (Unità 2)", "seriale": "8CC4102W28", "locazione": "Siracusa (Evento ICE)", "account": "Demo 2 (demoelettra1234@gmail.com)", "pwd": "Marketing2025 (in vigore dal 28/05/2025)", "note": "Postazione mobile configurata per evento ICE / Siracusa", "fonte": "Note Tecniche Andrea"},
    {"software": "Scudo Cyber", "tipologia": "Sicurezza / Endpoint Security", "licenza": "Licenza Proprietaria Leonardo Cyber Security", "modello": "HP Pro Mini 400 G9 (Unità 1)", "seriale": "8CC4102W27", "locazione": "Siracusa (Evento ICE)", "account": "Demo 1", "pwd": "N/A (Servizio gestito)", "note": "Protezione e sicurezza per postazione dimostrativa", "fonte": "Note Tecniche Andrea"},
    {"software": "Scudo Cyber", "tipologia": "Sicurezza / Endpoint Security", "licenza": "Licenza Proprietaria Leonardo Cyber Security", "modello": "HP Pro Mini 400 G9 (Unità 2)", "seriale": "8CC4102W28", "locazione": "Siracusa (Evento ICE)", "account": "Demo 2", "pwd": "N/A (Servizio gestito)", "note": "Protezione e sicurezza per postazione dimostrativa", "fonte": "Note Tecniche Andrea"},
    {"software": "CyberSolution + Codex", "tipologia": "Suite Dimostrativa / Cyber", "licenza": "Licenza Suite CyberSolution / Codex", "modello": "HP Z2 SFF G9 Workstation", "seriale": "CZC4027KWK", "locazione": "Roma", "account": "Service 02", "pwd": "Leonardo.1", "note": "Postazione Cybertech 2024 (No Office, No Wi-Fi)", "fonte": "Packing List CYBER / Note Andrea"},
    {"software": "Cyber Solution (Client)", "tipologia": "Applicativo / Client Cyber", "licenza": "Licenza Client Cyber Solution", "modello": "ASUS NUC 13 i7 (NUC13ANH)", "seriale": "S3ARAC001903P8B", "locazione": "Roma", "account": "Demo", "pwd": "-", "note": "Client per dimostrazioni Cyber Solution", "fonte": "Showroom Roma / Note Andrea"},
    {"software": "GenesiX Client", "tipologia": "Piattaforma C2 / Simulazione", "licenza": "Licenza GenesiX Client / Leonardo", "modello": "Tactical Table (Tavolo Tattico Touch)", "seriale": "00031", "locazione": "Roma", "account": "tactical", "pwd": "-", "note": "Applicativo di controllo tattico interattivo", "fonte": "Showroom Roma / Note Andrea"},
    {"software": "MCX Client (Mission Critical Services)", "tipologia": "Comunicazioni Critiche / MCPTT", "licenza": "Licenza Client MCX Leonardo", "modello": "ASUS Mini PC PN64-E1-B", "seriale": "RBMRCG006602FJC", "locazione": "Roma", "account": "Operator 1", "pwd": "-", "note": "Postazione dimostrativa servizi MCX / Push-to-Talk", "fonte": "Showroom Roma / Note Andrea"},
    {"software": "Dispatcher MCCR", "tipologia": "Centrale Operativa / Dispatching", "licenza": "Licenza Dispatcher MCCR Leonardo", "modello": "Intel NUC kit", "seriale": "BTDN838003V5", "locazione": "Roma", "account": "Dispatcher", "pwd": "-", "note": "Console operatore per dispatching comunicazioni radio/IP", "fonte": "Showroom Roma / Note Andrea"},
    {"software": "Windows 11 Pro Workstation 23H2", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata di fabbrica", "modello": "HP Workstation Z4 G5 minitower (1/2)", "seriale": "CZC4317KVK", "locazione": "Roma", "account": "Local Admin", "pwd": "Leonardo.1", "note": "Postazione Workstation Z4", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Pro Workstation 23H2", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata di fabbrica", "modello": "HP Workstation Z4 G5 minitower (2/2)", "seriale": "CZC4317KVJ", "locazione": "Roma", "account": "Local Admin", "pwd": "Leonardo.1", "note": "Postazione Workstation Z4", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Pro 23H2", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "HP Workstation Z2 Desktop (1/3)", "seriale": "CZC4027KWK", "locazione": "Roma", "account": "Service 02", "pwd": "Leonardo.1", "note": "Showroom Roma", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Pro 23H2", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "HP Workstation Z2 Desktop (2/3)", "seriale": "CZC4027KWJ", "locazione": "Roma", "account": "Local Admin", "pwd": "Leonardo.1", "note": "Showroom Roma", "fonte": "Inventario Leonardo"},
    {"software": "Windows 10 Pro / Enterprise", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "HP Workstation Z2 Desktop (3/3)", "seriale": "CZC3118DC4", "locazione": "Roma", "account": "Local Admin", "pwd": "Leonardo.1", "note": "Showroom Roma", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Pro", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "HP Pro Mini 400 G9 (Unità 1)", "seriale": "8CC4102W27", "locazione": "Siracusa (Evento ICE)", "account": "Demo 1", "pwd": "Leonardo.1", "note": "Postazione Evento ICE", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Pro", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "HP Pro Mini 400 G9 (Unità 2)", "seriale": "8CC4102W28", "locazione": "Siracusa (Evento ICE)", "account": "Demo 2", "pwd": "Leonardo.1", "note": "Postazione Evento ICE", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Home", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "ASUS Mini PC PN64-E1", "seriale": "RBMRCG006527BU8", "locazione": "Chieti (Showroom)", "account": "User", "pwd": "Leonardo.1", "note": "Showroom Chieti", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Home", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "ASUS NUC 13 i7 (NUC13AHN - 1/5)", "seriale": "S3ARAC001903P8B", "locazione": "Roma", "account": "User", "pwd": "Leonardo.1", "note": "Showroom Roma", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Home", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "ASUS NUC 13 i7 (NUC13AHN - 2/5)", "seriale": "S3ARAC001885RJN", "locazione": "Roma", "account": "User", "pwd": "Leonardo.1", "note": "Showroom Roma", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Home", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "ASUS NUC 13 i7 (NUC13AHN - 3/5)", "seriale": "S3ARAC00190079F", "locazione": "Roma", "account": "User", "pwd": "Leonardo.1", "note": "Showroom Roma", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Home", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "ASUS NUC 13 i7 (NUC13AHN - 4/5)", "seriale": "S3ARAC001875R6J", "locazione": "Roma", "account": "User", "pwd": "Leonardo.1", "note": "Showroom Roma", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11 Home", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "ASUS NUC 13 i7 (NUC13AHN - 5/5)", "seriale": "S3ARAC001904CBX", "locazione": "Roma", "account": "User", "pwd": "Leonardo.1", "note": "Showroom Roma", "fonte": "Inventario Leonardo"},
    {"software": "Windows 11", "tipologia": "Sistema Operativo", "licenza": "OEM / Preinstallata", "modello": "Notebook Dell Alienware M16 R2", "seriale": "HYQMF64", "locazione": "Roma", "account": "Alienware", "pwd": "Leonardo.1", "note": "Gaming Workstation Demo", "fonte": "Inventario Leonardo"}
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

    # Ricarica licenze
    c.execute("DELETE FROM licenze")
    for d in DATI_CENSIMENTO:
        c.execute("""
            INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            d["seriale"].strip(), d["software"], d["tipologia"], d["licenza"], d["modello"], d["locazione"], d["account"], d["pwd"], d["note"], d["fonte"]
        ))
    conn.commit()

    # Se l'inventario è vuoto (o mancano i beni censiti), popolalo in automatico
    c.execute("SELECT COUNT(*) FROM inventario")
    count_inv = c.fetchone()[0]

    # Prepara la mappa dei dispositivi unici dall'Excel
    dispositivi_unici = {}
    for d in DATI_CENSIMENTO:
        s = d["seriale"].strip().upper()
        if s and s not in dispositivi_unici:
            dispositivi_unici[s] = d

    if count_inv == 0:
        prog = 1
        for s, d in dispositivi_unici.items():
            cespite_code = f"DIR{prog:04d}"
            prog += 1
            # Associa foto se corrisponde ai nomi file
            foto = ""
            mod_low = d["modello"].lower()
            if "alienware" in mod_low:
                foto = "/immagini/dell alienware m16 r2.jpg"
            elif "z2" in mod_low:
                foto = "/immagini/hp workstation z2.jpg"
            elif "z4" in mod_low:
                foto = "/immagini/hp workstation z4 g5.jpg"
            elif "pro mini" in mod_low:
                foto = "/immagini/hp pro mini 400 g9.jpg"
            elif "tactical" in mod_low:
                foto = "/immagini/Tactical Table.jpg"

            c.execute("""
                INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                cespite_code,
                d["seriale"],
                d["modello"],
                d["locazione"],
                "30/09/2026",
                d["account"] or "Demo Showroom",
                d["pwd"] or "",
                "Windows 11 Pro" if "Pro" in d["software"] else "Windows 11",
                f"Asset censito - {d['tipologia']}",
                d["note"],
                "RDA-CENSIMENTO-2026",
                foto
            ))
        conn.commit()
    else:
        # Se c'erano già record, controlla se mancano quelli dell'Excel e inseriscili
        c.execute("SELECT seriale FROM inventario")
        esistenti = set((r["seriale"] or "").strip().upper() for r in c.fetchall())
        prog = count_inv + 1
        for s, d in dispositivi_unici.items():
            if s not in esistenti:
                c.execute("""
                    INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    f"DIR{prog:04d}",
                    d["seriale"],
                    d["modello"],
                    d["locazione"],
                    "30/09/2026",
                    d["account"] or "Demo Showroom",
                    d["pwd"] or "",
                    "Windows 11 Pro" if "Pro" in d["software"] else "Windows 11",
                    f"Asset censito - {d['tipologia']}",
                    d["note"],
                    "RDA-CENSIMENTO-2026",
                    ""
                ))
                prog += 1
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
