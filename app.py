import os
import sqlite3
import pandas as pd
from fastapi import FastAPI, HTTPException, Header, UploadFile, File
from fastapi.responses import HTMLResponse, Response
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

# Dispositivi iniziali di default (usati solo se il database è completamente vuoto la prima volta)
DISPOSITIVI_INIZIALI = [
    {"cespite": "8031000000", "seriale": "CZC4317KVK", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "RDA: 3100139811 | OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    {"cespite": "GEN-01", "seriale": "RF8HB3N0TBF", "modello": "Smart Phone SAMSUNG Galaxy S7 edge", "ubicazione": "Genova", "ultima_rilevazione": "01/10/2026", "utente": "Claudio Rando", "password": "/", "os": "Android", "specifiche": "Smartphone Demo Genova", "destinazione": "Genova", "rda": "RDA: 3.100022e+09 | OdA: 8.000043e+09", "foto_url": ""},
    {"cespite": "CHI-01", "seriale": "4123115010103730", "modello": "Yealink VoIP Phone SIP-T23G", "ubicazione": "Chieti", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Telefono VoIP", "destinazione": "Chieti", "rda": "RDA: 3.100079e+09", "foto_url": ""}
]

LICENZE_INIZIALI = [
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

    # Popola le licenze solo se la tabella è vuota
    c.execute("SELECT COUNT(*) FROM licenze")
    if c.fetchone()[0] == 0:
        for d in LICENZE_INIZIALI:
            c.execute("INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (d["seriale_macchina"], d["nome_software"], d["tipologia"], d["tipo_licenza"], d["modello_macchina"], d["locazione"], d["account"], d["password"], d["note"], d["fonte"]))
        conn.commit()

    # Popola l'inventario solo se la tabella è completamente vuota la prima volta
    c.execute("SELECT COUNT(*) FROM inventario")
    if c.fetchone()[0] == 0:
        for a in DISPOSITIVI_INIZIALI:
            c.execute("INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (a.get("cespite"), a.get("seriale"), a.get("modello"), a.get("ubicazione"), a.get("ultima_rilevazione"), a.get("utente"), a.get("password"), a.get("os"), a.get("specifiche"), a.get("destinazione"), a.get("rda"), a.get("foto_url")))
        conn.commit()
    conn.close()

init_db()

def verifica_admin(u, p):
    if u != ADMIN_USER or p != ADMIN_PASS:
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

class ExportIdsModel(BaseModel):
    ids: List[int]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8">
  <title>Asset & Hardware Directory</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-100 text-slate-800 min-h-screen">
  <nav class="bg-slate-900 text-white p-4 shadow">
    <div class="max-w-5xl mx-auto flex justify-between items-center">
      <div class="font-bold text-lg">Hardware & Software Directory</div>
      <div id="authStatus"><button onclick="openLoginModal()" class="bg-blue-600 text-xs px-3 py-1.5 rounded font-semibold">🔒 Login Admin</button></div>
    </div>
  </nav>

  <div class="max-w-5xl mx-auto p-6">
    <!-- BARRA PULITA CON SOLO IL PULSANTE DI EXPORT E SELEZIONE A COMPARSA -->
    <div class="mb-6 bg-white rounded-xl p-4 shadow-sm border flex justify-between items-center gap-3">
      <div id="pannelloSelezione" class="hidden flex items-center gap-4 bg-blue-900 text-white px-4 py-2 rounded-lg">
        <label class="flex items-center gap-2 text-xs font-bold cursor-pointer">
          <input type="checkbox" id="selectAllCheckbox" onclick="toggleSelezionaTutti(this)" class="w-4 h-4 rounded text-emerald-500">
          <span class="uppercase">SELEZIONA TUTTI</span>
        </label>
        <span id="counterSelezionati" class="text-xs bg-emerald-600 px-2.5 py-1 rounded-full font-bold">0 selezionati</span>
        <button onclick="esportaExcelSelezionati()" class="bg-emerald-600 hover:bg-emerald-700 text-white text-xs px-4 py-1.5 rounded-lg font-bold">⬇️ Conferma e Scarica</button>
      </div>
      <div class="flex gap-2">
        <button id="btnAttivaSelezione" onclick="attivaModalitaSelezione()" class="bg-emerald-600 hover:bg-emerald-700 text-white text-xs px-5 py-2.5 rounded-lg font-bold shadow-md">📊 Esporta Excel / CSV</button>
      </div>
    </div>

    <div class="bg-white rounded-xl shadow-sm border p-6 mb-6">
      <div class="flex gap-2">
        <input id="searchQuery" type="text" placeholder="Cerca dispositivo per modello, seriale, cespite o sede..." class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" onkeydown="if(event.key==='Enter')eseguiRicerca()">
        <button onclick="eseguiRicerca()" class="bg-blue-600 text-white px-6 py-2 rounded-lg font-semibold shadow">Cerca</button>
      </div>
    </div>

    <div id="adminActions" class="hidden mb-6 flex gap-2">
      <button onclick="apriFormNuovo()" class="bg-emerald-600 text-white px-4 py-2 rounded-lg text-sm font-semibold">➕ Aggiungi Nuovo Asset</button>
    </div>

    <div id="risultati" class="space-y-4"></div>
  </div>

  <!-- MODAL LOGIN -->
  <div id="loginModal" class="fixed inset-0 bg-black/40 flex items-center justify-center hidden z-50">
    <div class="bg-white rounded-xl p-6 w-96 shadow-2xl border">
      <h3 class="text-lg font-bold mb-4">Login Admin</h3>
      <div class="space-y-3">
        <input id="loginUser" type="text" placeholder="Utente" class="w-full border rounded px-3 py-1.5 text-sm">
        <input id="loginPass" type="password" placeholder="Password" class="w-full border rounded px-3 py-1.5 text-sm">
        <p id="loginError" class="text-xs text-red-500 hidden">Credenziali errate</p>
      </div>
      <div class="flex justify-end gap-2 mt-5">
        <button onclick="closeLoginModal()" class="px-3 py-1.5 text-sm">Annulla</button>
        <button onclick="eseguiLogin()" class="bg-blue-600 text-white px-4 py-1.5 text-sm rounded">Accedi</button>
      </div>
    </div>
  </div>

  <!-- MODAL ASSET -->
  <div id="assetModal" class="fixed inset-0 pointer-events-none hidden z-50">
    <div id="assetModalBox" class="pointer-events-auto absolute bg-white rounded-2xl shadow-2xl border w-full max-w-xl max-h-[88vh] flex flex-col overflow-hidden" style="top: 50px; left: calc(50% - 288px);">
      <div id="modalHeader" class="bg-slate-100 px-6 py-3.5 border-b flex justify-between items-center cursor-grab">
        <h3 id="modalTitle" class="font-bold text-slate-900 text-sm">Gestione Asset</h3>
        <button onclick="closeAssetModal()" class="text-xl font-bold">&times;</button>
      </div>
      <div class="p-6 overflow-y-auto space-y-4 text-sm">
        <input type="hidden" id="formId">
        <div class="grid grid-cols-2 gap-3">
          <div><label class="text-xs font-semibold">Cespite *</label><input id="formCespite" type="text" class="w-full border rounded px-2.5 py-1.5 font-mono"></div>
          <div><label class="text-xs font-semibold">Seriale *</label><input id="formSeriale" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div class="col-span-2"><label class="text-xs font-semibold">Modello *</label><input id="formModello" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div><label class="text-xs font-semibold">Ubicazione</label><input id="formUbicazione" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div><label class="text-xs font-semibold">Ultima Rilevazione</label><input id="formRilevazione" type="text" class="w-full border rounded px-2.5 py-1.5 text-xs bg-slate-50" readonly></div>
          <div><label class="text-xs font-semibold">Utente</label><input id="formUtente" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div><label class="text-xs font-semibold">Password</label><input id="formPassword" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div><label class="text-xs font-semibold">OS</label><input id="formOS" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div><label class="text-xs font-semibold">RDA & OdA</label><input id="formRDA" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div class="col-span-2"><label class="text-xs font-semibold">Specifiche</label><input id="formSpecifiche" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div class="col-span-2"><label class="text-xs font-semibold">Destinazione</label><input id="formDestinazione" type="text" class="w-full border rounded px-2.5 py-1.5"></div>
          <div class="col-span-2 border-t pt-3">
            <label class="text-xs font-semibold block mb-1">🖼️ Carica Foto</label>
            <div class="flex gap-2 items-center">
              <input id="fileFotoInput" type="file" accept="image/*" class="text-xs">
              <button type="button" onclick="caricaFotoLocale()" class="bg-slate-700 text-white text-xs px-3 py-1.5 rounded">Carica</button>
            </div>
            <input id="formFoto" type="hidden">
            <p id="fotoStatus" class="text-xs text-slate-500 mt-1 italic"></p>
          </div>
        </div>
      </div>
      <div class="bg-slate-50 px-6 py-3 border-t flex justify-between items-center">
        <button id="btnEliminaModal" type="button" onclick="eliminaAssetDaForm()" class="hidden bg-rose-50 text-rose-700 text-xs px-3 py-1.5 rounded font-semibold">Elimina</button>
        <div class="flex gap-2">
          <button onclick="closeAssetModal()" class="px-3 py-1.5 text-sm">Annulla</button>
          <button onclick="salvaDatiAsset()" class="bg-blue-600 text-white px-5 py-1.5 text-sm rounded">Salva</button>
        </div>
      </div>
    </div>
  </div>

  <script>
    let loggedUser = null, loggedPass = null, currentResults = [], idSelezionati = new Set(), modalitaSelezioneAttiva = false;

    function openLoginModal() { document.getElementById("loginModal").classList.remove("hidden"); }
    function closeLoginModal() { document.getElementById("loginModal").classList.add("hidden"); }
    function closeAssetModal() { document.getElementById("assetModal").classList.add("hidden"); }

    function attivaModalitaSelezione() {
      modalitaSelezioneAttiva = !modalitaSelezioneAttiva;
      const pannello = document.getElementById("pannelloSelezione");
      const btn = document.getElementById("btnAttivaSelezione");
      if (modalitaSelezioneAttiva) {
        pannello.classList.remove("hidden");
        btn.innerText = "❌ Annulla Esportazione";
        btn.className = "bg-rose-600 hover:bg-rose-700 text-white text-xs px-5 py-2.5 rounded-lg font-bold shadow-md";
      } else {
        pannello.classList.add("hidden");
        btn.innerText = "📊 Esporta Excel / CSV";
        btn.className = "bg-emerald-600 hover:bg-emerald-700 text-white text-xs px-5 py-2.5 rounded-lg font-bold shadow-md";
        idSelezionati.clear();
      }
      renderizzaVista();
    }

    function toggleSelezionaTutti(master) {
      document.querySelectorAll(".item-checkbox").forEach(cb => {
        cb.checked = master.checked;
        const id = parseInt(cb.dataset.id);
        if (master.checked) idSelezionati.add(id); else idSelezionati.delete(id);
      });
      document.getElementById("counterSelezionati").innerText = `${idSelezionati.size} selezionati`;
    }

    function gestisciSingolaSelezione(cb) {
      const id = parseInt(cb.dataset.id);
      if (cb.checked) idSelezionati.add(id); else { idSelezionati.delete(id); document.getElementById("selectAllCheckbox").checked = false; }
      document.getElementById("counterSelezionati").innerText = `${idSelezionati.size} selezionati`;
    }

    async function esportaExcelSelezionati() {
      if (idSelezionati.size === 0) { alert("Seleziona almeno un dispositivo!"); return; }
      const res = await fetch("/esporta_excel", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ids: Array.from(idSelezionati) }) });
      if (res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a"); a.href = url; a.download = "inventario_selezionato.csv"; document.body.appendChild(a); a.click(); a.remove();
        attivaModalitaSelezione();
      }
    }

    function eseguiLogin() {
      const u = document.getElementById("loginUser").value.trim();
      const p = document.getElementById("loginPass").value.trim();
      if (u === "Terminee" && p === "Eli0105!") {
        loggedUser = u; loggedPass = p;
        document.getElementById("authStatus").innerHTML = `<span class="text-xs text-emerald-400 font-semibold">Connesso: ${u}</span>`;
        document.getElementById("adminActions").classList.remove("hidden");
        closeLoginModal(); eseguiRicerca();
      } else { document.getElementById("loginError").classList.remove("hidden"); }
    }

    async function eseguiRicerca() {
      const q = document.getElementById("searchQuery").value.trim();
      const res = await fetch(`/cerca?testo=${encodeURIComponent(q)}`);
      currentResults = await res.json();
      renderizzaVista();
    }

    function renderizzaVista() {
      const cont = document.getElementById("risultati");
      if (!currentResults.length) { cont.innerHTML = "<div class='p-6 bg-white rounded border text-center'>Nessun bene trovato.</div>"; return; }
      cont.innerHTML = currentResults.map(item => {
        const isChecked = idSelezionati.has(item.id) ? "checked" : "";
        const checkboxHtml = modalitaSelezioneAttiva ? `<input type="checkbox" data-id="${item.id}" ${isChecked} onclick="gestisciSingolaSelezione(this)" class="item-checkbox w-5 h-5 rounded text-blue-600 cursor-pointer mr-3">` : '';
        return `
        <div class="bg-white rounded-xl shadow-sm border p-5 flex items-center justify-between">
          <div class="flex items-center w-full">
            ${checkboxHtml}
            <div class="flex-grow">
              <div class="flex justify-between items-start">
                <span class="text-xs uppercase bg-blue-50 text-blue-700 px-2 py-0.5 rounded font-bold">${item.ubicazione || '-'}</span>
                ${loggedUser ? `<button onclick='apriFormModifica(${JSON.stringify(item)})' class="text-xs bg-slate-100 hover:bg-slate-200 px-2.5 py-1 rounded font-semibold">✏️ Modifica</button>` : ''}
              </div>
              <h2 class="text-lg font-bold mt-1">${item.modello}</h2>
              <div class="grid grid-cols-2 md:grid-cols-3 gap-2 text-xs mt-2 text-slate-600">
                <p><strong>Cespite:</strong> ${item.cespite || '-'}</p>
                <p><strong>Seriale:</strong> <span class="font-mono font-semibold">${item.seriale || '-'}</span></p>
                <p><strong>Utente:</strong> ${item.utente || '-'}</p>
              </div>
            </div>
          </div>
        </div>`;
      }).join("");
    }

    async function caricaFotoLocale() {
      const f = document.getElementById("fileFotoInput").files[0];
      if (!f) return alert("Seleziona file");
      const fd = new FormData(); fd.append("file", f);
      const res = await fetch("/upload_foto", { method: "POST", headers: { "auth-user": loggedUser, "auth-pass": loggedPass }, body: fd });
      if (res.ok) { const d = await res.json(); document.getElementById("formFoto").value = d.url; document.getElementById("fotoStatus").innerText = "Caricata!"; }
    }

    async function salvaDatiAsset() {
      const payload = {
        id: document.getElementById("formId").value ? parseInt(document.getElementById("formId").value) : null,
        cespite: document.getElementById("formCespite").value,
        seriale: document.getElementById("formSeriale").value,
        modello: document.getElementById("formModello").value,
        ubicazione: document.getElementById("formUbicazione").value,
        ultima_rilevazione: "01/10/2026",
        utente: document.getElementById("formUtente").value,
        password: document.getElementById("formPassword").value,
        os: document.getElementById("formOS").value,
        specifiche: document.getElementById("formSpecifiche").value,
        destinazione: document.getElementById("formDestinazione").value,
        rda: document.getElementById("formRDA").value,
        foto_url: document.getElementById("formFoto").value
      };
      const res = await fetch("/salva", { method: "POST", headers: { "Content-Type": "application/json", "auth-user": loggedUser, "auth-pass": loggedPass }, body: JSON.stringify(payload) });
      if (res.ok) { closeAssetModal(); eseguiRicerca(); } else { alert("Errore salvataggio o non autorizzato"); }
    }

    function apriFormModifica(item) {
      document.getElementById("formId").value = item.id;
      document.getElementById("formCespite").value = item.cespite || "";
      document.getElementById("formSeriale").value = item.seriale || "";
      document.getElementById("formModello").value = item.modello || "";
      document.getElementById("formUbicazione").value = item.ubicazione || "";
      document.getElementById("formUtente").value = item.utente || "";
      document.getElementById("formPassword").value = item.password || "";
      document.getElementById("formOS").value = item.os || "";
      document.getElementById("formRDA").value = item.rda || "";
      document.getElementById("formSpecifiche").value = item.specifiche || "";
      document.getElementById("formDestinazione").value = item.destinazione || "";
      document.getElementById("formFoto").value = item.foto_url || "";
      document.getElementById("btnEliminaModal").classList.remove("hidden");
      document.getElementById("assetModal").classList.remove("hidden");
    }

    async function apriFormNuovo() {
      document.getElementById("formId").value = "";
      document.getElementById("formCespite").value = "";
      document.getElementById("formSeriale").value = "";
      document.getElementById("formModello").value = "";
      document.getElementById("formUbicazione").value = "Laurentina";
      document.getElementById("formUtente").value = "";
      document.getElementById("formPassword").value = "";
      document.getElementById("formOS").value = "";
      document.getElementById("formRDA").value = "";
      document.getElementById("formSpecifiche").value = "";
      document.getElementById("formDestinazione").value = "";
      document.getElementById("formFoto").value = "";
      document.getElementById("btnEliminaModal").classList.add("hidden");
      document.getElementById("assetModal").classList.remove("hidden");
    }

    window.onload = () => eseguiRicerca();
  </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_TEMPLATE

@app.get("/cerca")
def cerca(testo: str = ""):
    conn = get_db()
    c = conn.cursor()
    query = "SELECT * FROM inventario WHERE cespite LIKE ? OR seriale LIKE ? OR modello LIKE ? OR ubicazione LIKE ? OR utente LIKE ? ORDER BY id ASC"
    param = f"%{testo}%"
    rows = c.execute(query, (param, param, param, param, param)).fetchall()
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

@app.post("/upload_foto")
async def upload_foto(file: UploadFile = File(...), auth_user: Optional[str] = Header(None), auth_pass: Optional[str] = Header(None)):
    if auth_user != ADMIN_USER or auth_pass != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Non autorizzato")
    file_path = os.path.join(IMG_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    return {"url": f"/immagini/{file.filename}"}
