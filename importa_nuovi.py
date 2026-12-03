"""
Aggiunge a inventario.db i dispositivi nuovi di Campi Bisenzio e Chieti.

- NON modifica ne' cancella nessun dispositivo esistente.
- Salta i doppioni: un dispositivo e' un doppione se il seriale e' gia' nel DB
  (confronto senza spazi, senza maiuscole/minuscole, senza punto finale).
  Per i pezzi senza seriale il doppione si riconosce da modello + sede.
- Prima di scrivere fa una copia del DB nella cartella backup/.

Uso (nella cartella Gestione-cespiti, accanto a inventario.db):
    py importa_nuovi.py --prova     (mostra cosa farebbe, non scrive nulla)
    py importa_nuovi.py             (importa davvero)
Si puo' rilanciare quante volte vuoi: la seconda volta non aggiunge niente.
"""
import os
import re
import shutil
import sqlite3
import sys
from datetime import datetime

CARTELLA = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(CARTELLA, "inventario.db")
PROVA = "--prova" in sys.argv
OGGI = datetime.now().strftime("%d/%m/%Y")

# (modello, seriale, destinazione d'uso) -> sede Campi Bisenzio
CAMPI_BISENZIO = [
    ("FORTIWIFI - 81F - 2R - 3G4G - P0E", "FW81FDK23000183", "Usato per fiere"),
    ("ASUS PN64 -E1 - B", "RBMRCG006602FJC", "MCX CLIENT"),
    ("Galaxy XCover7 Pro SM-G766B", "R5CY90BYLQB", "Usato per fiere"),
    ("iSafe Mobile IS540.1 Set M540A01", "540126090478", "Usato per fiere"),
    ("HP Z2 Mini PC G9", "8CN45101ZT", "Video Streaming"),
    ("HP Z2 Mini PC G5", "8CN2140GF2", "SC2 Client"),
    ("HP Z2 SFF G9", "CZC4027KWK", "CODEX"),
    ("ASUS NUC13ANH", "S3ARAC001903P8B", "Usato per fiere"),
    ("RugGear RG760", "760CN20G06D0008", "Usato per fiere"),
    ("Asus Surface Pro 10 2079", "BK33BXX24203M4", "Usato per fiere"),
    ("Asus Surface Pro 4", "004262754853", "Usato per fiere"),
    ("Asus Surface 5G 2077", "0F36MYG26103T3", "Usato per fiere"),
    ("Inter NUC NUC8HN", "BTHN902001VN", "X2030 Console"),
    ("FortiAP 243K", "FP243KTF26009452", "Magazzino Campi"),
    ("Asus PE200U", "R4AECG001201ZV3", "Cyber Solution"),
    ("FORTIWIFI - 81F - 2R - 3G4G - P0E", "FW81FPTK21001134", "Usato per fiere"),
]

# (modello, seriale, specifiche) -> sede Chieti
# un dispositivo per ogni seriale; i pezzi senza seriale sono una scheda con la quantita'
CHIETI = [
    ("Dell P2419H", "235JX63", "Monitor"),
    ("Dell P2419H", "2B5JX63", "Monitor"),
    ("HP E27 G4", "CNK0470698", "Monitor"),
    ("HP E27 G4", "CNK1321TJJ", "Monitor"),
    ("Dell Monitor", "J0J7BR2", "Monitor"),
    ("Dell Monitor", "J0JRNR2", "Monitor"),
    ("Dell Monitor", "J0JQNR2", "Monitor"),
    ("HP Z8 G4 Workstation (Z3Z16AV)", "CZC050C9SX", "PC (workstation)"),
    ("ASUS PN60", "L4MRCG002004Z5P", "Mini PC"),
    ("Tastiera e Mouse DELL e Logitech", "", "Quantita: 8"),
    ("iiyama ProLite T2735MSC-B3", "1181810301956", "Monitor"),
    ("Intel NUC (serie NUC7DN)", "", "Mini PC - MAC Wi-Fi: 48:AA:72:9B:FB:9F"),
    ("Samsung Galaxy S7 Edge", "R58J145H4HZ", "Smartphone"),
    ("Samsung Galaxy S22", "RFCT81LDHBT", "Smartphone"),
    ("Leonardo eAM4000", "744-1119/01", ""),
    ("RugGear RG 725", "725EU20D03D00589", "Smartphone"),
    ("RugGear RG 725", "725EU20D03D00197", "Smartphone"),
    ("HP USB-C Dock G5 (HSN-IX02)", "L64086-001", "Docking station"),
    ("ASUS PN64-E1", "RBMRCG006527BU8", "Mini PC"),
    ("Leonardo MousePad", "", "Quantita: 3"),
]


def norm_seriale(s):
    s = re.sub(r"\s+", "", str(s or "")).upper().rstrip(".")
    return "" if s in ("", "/", "-", "N/A") else s


def norm_testo(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().upper()


def costruisci_nuovi():
    nuovi = []
    for modello, seriale, dest in CAMPI_BISENZIO:
        nuovi.append({"modello": modello, "seriale": seriale, "ubicazione": "Campi Bisenzio",
                      "destinazione": dest, "specifiche": ""})
    for modello, seriale, spec in CHIETI:
        nuovi.append({"modello": modello, "seriale": seriale, "ubicazione": "Chieti",
                      "destinazione": "Chieti", "specifiche": spec})
    return nuovi


def main():
    if not os.path.exists(DB_PATH):
        print("inventario.db non trovato in:", CARTELLA)
        print("Metti questo script nella stessa cartella di inventario.db.")
        return

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    righe = c.execute("SELECT seriale, modello, ubicazione FROM inventario").fetchall()
    prima = len(righe)
    seriali = {norm_seriale(r[0]) for r in righe if norm_seriale(r[0])}
    senza_seriale = {(norm_testo(r[1]), norm_testo(r[2])) for r in righe if not norm_seriale(r[0])}

    aggiunti, saltati = [], []
    for d in costruisci_nuovi():
        ns = norm_seriale(d["seriale"])
        if ns:
            doppione = ns in seriali
        else:
            doppione = (norm_testo(d["modello"]), norm_testo(d["ubicazione"])) in senza_seriale
        if doppione:
            saltati.append(d)
            continue
        aggiunti.append(d)
        # aggiorno gli indici in memoria: evita doppioni anche tra le righe nuove
        if ns:
            seriali.add(ns)
        else:
            senza_seriale.add((norm_testo(d["modello"]), norm_testo(d["ubicazione"])))

    print("Dispositivi nel DB prima:", prima)
    print("\nDA AGGIUNGERE (%d):" % len(aggiunti))
    for d in aggiunti:
        print("  + [%s] %s  %s" % (d["ubicazione"], d["modello"], d["seriale"] or "(senza seriale)"))
    print("\nSALTATI perche' gia' presenti (%d):" % len(saltati))
    for d in saltati:
        print("  = [%s] %s  %s" % (d["ubicazione"], d["modello"], d["seriale"] or "(senza seriale)"))

    if PROVA:
        print("\nPROVA: non e' stato scritto nulla.")
        conn.close()
        return
    if not aggiunti:
        print("\nNiente da aggiungere.")
        conn.close()
        return

    os.makedirs(os.path.join(CARTELLA, "backup"), exist_ok=True)
    bk = os.path.join(CARTELLA, "backup", datetime.now().strftime("inventario_prima_import_%Y%m%d_%H%M%S.db"))
    shutil.copy2(DB_PATH, bk)

    for d in aggiunti:
        c.execute("""
            INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione,
                                    utente, password, os, specifiche, destinazione, rda, foto_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, ("", d["seriale"], d["modello"], d["ubicazione"], OGGI,
              "", "", "", d["specifiche"], d["destinazione"], "", ""))
    conn.commit()
    dopo = c.execute("SELECT COUNT(*) FROM inventario").fetchone()[0]
    conn.close()
    print("\nFatto. Dispositivi nel DB dopo:", dopo, "(backup:", os.path.basename(bk) + ")")


if __name__ == "__main__":
    main()
