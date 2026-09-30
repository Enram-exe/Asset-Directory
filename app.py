import os
import sqlite3
import openpyxl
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

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def trova_foto(nome_modello: str, specifiche: str = "") -> str:
    testo = f"{nome_modello} {specifiche}".lower()
    estensioni = (".jpg", ".jpeg", ".png", ".webp")
    for file in os.listdir("."):
        if file.lower().endswith(estensioni):
            nome_base = os.path.splitext(file)[0].lower()
            if nome_base in testo or any(parola in testo for parola in nome_base.split() if len(parola) > 3):
                return f"/{file}"
    return ""

def popola_da_excel():
    conn = get_db()
    c = conn.cursor()
    
    # 1. Creazione tabelle se non esistono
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

    # 2. Caricamento Licenze Applicative dal censimento Excel (escludendo Windows/Sistemi Operativi)
    file_licenze = "CENSIMENTO_SOFTWARE_LICENZE_E_INSTALLAZIONI.xlsx"
    if os.path.exists(file_licenze):
        try:
            c.execute("DELETE FROM licenze")
            wb = openpyxl.load_workbook(file_licenze, data_only=True)
            sheet = wb.active
            for row in sheet.iter_rows(min_row=2, values_only=True):
                if not any(row):
                    continue
                (nome, tip, lic, mod, ser, loc, acc, pwd, note, fonte) = (list(row) + [None]*10)[:10]
                nome_str = str(nome or "").strip()
                tip_str = str(tip or "").strip()
                
                # Esclude i sistemi operativi per evitare duplicazioni
                if "windows" in nome_str.lower() or "sistema operativo" in tip_str.lower() or "os" in tip_str.lower():
                    continue
                
                c.execute("""
                    INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(ser or "").strip(), nome_str, tip_str, str(lic or "").strip(),
                    str(mod or "").strip(), str(loc or "").strip(), str(acc or "").strip(),
                    str(pwd or "").strip(), str(note or "").strip(), str(fonte or "").strip()
                ))
            conn.commit()
        except Exception as e:
            print(f"Errore lettura licenze: {e}")

    # 3. Se l'inventario è vuoto, importa automaticamente tutti i beni presenti nei fogli Excel
    c.execute("SELECT COUNT(*) FROM inventario")
    if c.fetchone()[0] == 0:
        file_excel_presenti = [f for f in os.listdir(".") if f.endswith(".xlsx") and "censimento" not in f.lower()]
        seriali_inseriti = set()
        
        for file_xls in file_excel_presenti:
            try:
                wb = openpyxl.load_workbook(file_xls, data_only=True)
                for sheetname in wb.sheetnames:
                    sheet = wb[sheetname]
                    # Legge intestazioni riga 1
                    headers = [str(cell.value or "").strip().lower() for cell in sheet[1]]
                    
                    for row in sheet.iter_rows(min_row=2, values_only=True):
                        if not any(row):
                            continue
                        row_dict = {headers[i]: (str(row[i]).strip() if i < len(row) and row[i] is not None and str(row[i]).strip() != "nan" else "") for i in range(len(headers))}
                        
                        modello = row_dict.get("descrizione bene / materiale") or row_dict.get("dispositivo / modello") or row_dict.get("modello") or ""
                        if not modello:
                            continue
                        
                        seriale = row_dict.get("serial number / service tag") or row_dict.get("serial number (s/n)") or row_dict.get("seriale") or ""
                        if seriale and seriale.strip() == "/":
                            seriale = ""
                        
                        # Evita inserimenti multipli dello stesso seriale
                        if seriale and seriale.upper() in seriali_inseriti:
                            continue
                        if seriale:
                            seriali_inseriti.add(seriale.upper())
                            
                        cespite = row_dict.get("asset") or row_dict.get("cespite") or ""
                        if cespite and cespite.strip() == "/":
                            cespite = ""
                            
                        ubicazione = row_dict.get("ubicazione") or "Magazzino / Roma"
                        utente = row_dict.get("utente") or ""
                        password = row_dict.get("password") or ""
                        os_nome = row_dict.get("sistema operativo") or row_dict.get("os") or ""
                        specifiche = row_dict.get("specifiche hardware") or row_dict.get("specifiche") or ""
                        
                        if not specifiche and "categoria" in row_dict:
                            specifiche = f"Cat: {row_dict.get('categoria','')} | P/N: {row_dict.get('part number (p/n)','')}".strip()
                            
                        destinazione = row_dict.get("destinazione d'uso a roma") or row_dict.get("destinazione / uso / dettaglio") or row_dict.get("destinazione") or ""
                        rda = row_dict.get("rda collegata") or row_dict.get("fonte dati") or row_dict.get("rda") or ""
                        foto = trova_foto(modello, specifiche)
                        
                        c.execute("""
                            INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            cespite, seriale, modello, ubicazione, "30/09/2026",
                            utente, password, os_nome, specifiche, destinazione, rda, foto
                        ))
                conn.commit()
            except Exception as e:
                print(f"Errore lettura {file_xls}: {e}")

    conn.close()

popola_da_excel()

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

# Endpoint dedicato per servire le immagini presenti nella cartella root
@app.get("/foto/{nome_file}")
def servi_foto(nome_file: str):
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
