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

# Elenco completo unificato dei beni (Beni assettizzati + Nuovi Cyber)
ASSET_INIZIALI = [
    # --- ASSET ORIGINALI (Beni assettizzati 2024-2025) ---
    {"cespite": "8031000000", "seriale": "CZC4317KVK", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Magazzino", "utente": "DemoRM", "password": "Leonardo.1", "os": "Win 11 Pro Workstation 23H2", "specifiche": "Xeon w3-2423, 32GB RAM, SSD 477+477GB, RTX A4000 32GB", "destinazione": "Workstation Cybertech 2024", "rda": "RDA 3100139811", "foto_url": "/hp workstation z4 g5.jpg"},
    {"cespite": "8031000002", "seriale": "CZC4317KVJ", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Magazzino", "utente": "DemoRM1", "password": "Leonardo.1", "os": "Win 11 Pro Workstation 23H2", "specifiche": "Xeon w3-2423, 32GB RAM, SSD 477+477GB, RTX A4000 32GB", "destinazione": "Workstation Cybertech 2024", "rda": "RDA 3100139811", "foto_url": "/hp workstation z4 g5.jpg"},
    {"cespite": "8031000001", "seriale": "CZC4027KWK", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Magazzino", "utente": "Service 02", "password": "Leonardo.1", "os": "Win 11 Pro 23H2", "specifiche": "i7-13700, 32GB RAM, SSD 477GB, nVidia T1000 8GB", "destinazione": "Cybertech 2024 Roma", "rda": "Note Andrea", "foto_url": "/hp workstation z2.jpg"},
    {"cespite": "8031000031", "seriale": "CZC3118DC4", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Magazzino", "utente": "DemoRM2", "password": "Leonardo.1", "os": "Windows 10", "specifiche": "Non specificato", "destinazione": "Cybertech 2024 Roma", "rda": "Note Andrea", "foto_url": "/hp workstation z2.jpg"},
    {"cespite": "8031000032", "seriale": "CZC4027KWJ", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Magazzino", "utente": "Service 01", "password": "Leonardo.1", "os": "Win 11 Pro 23H2", "specifiche": "i7-13700, 32GB RAM, SSD 477GB, nVidia T1000", "destinazione": "Cybertech 2024 Roma", "rda": "Note Andrea", "foto_url": "/hp workstation z2.jpg"},
    {"cespite": "8031000004", "seriale": "HYQMF64", "modello": "Laptop Dell Alienware M16 R2", "ubicazione": "Stanzino SR", "utente": "DemoRM3", "password": "Leonardo.1", "os": "Windows 10", "specifiche": "Ultra 7 155H, 32GB RAM, SSD 1TB, RTX 4070", "destinazione": "Sede Roma (in uso)", "rda": "RDA 3100158321/3100146238", "foto_url": ""},
    {"cespite": "8031000008", "seriale": "FG3TSB4", "modello": "Dell Alienware M16 R2 (seconda unità)", "ubicazione": "Stanzino SR", "utente": "", "password": "", "os": "", "specifiche": "Ultra 7 155H, 16GB RAM, SSD 1TB, RTX 4070", "destinazione": "Sede Roma (in uso)", "rda": "RDA 3100158321/3100146238", "foto_url": ""},
    {"cespite": "8031000033", "seriale": "S3ARAC001903P8B", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Stanzino SR", "utente": "DemoRM03", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P, Check Number: XEY3", "destinazione": "Cybertech 2025 Roma", "rda": "RDA 3100158321", "foto_url": ""},
    {"cespite": "8031000034", "seriale": "S3ARAC001885RJN", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Stanzino SR", "utente": "DemoRM04", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P, Check Number: F41N", "destinazione": "Cybertech 2025 Roma", "rda": "RDA 3100158321", "foto_url": ""},
    {"cespite": "8031000035", "seriale": "S3ARAC00190079F", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Stanzino SR", "utente": "DemoRM05", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P, Check Number: 0CMR", "destinazione": "Cybertech 2025 Roma", "rda": "RDA 3100158321", "foto_url": ""},
    {"cespite": "8031000036", "seriale": "S3ARAC001874R6J", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Stanzino SR", "utente": "DemoRM06", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P, Check Number: HARY", "destinazione": "Cybertech 2025 Roma", "rda": "RDA 3100158321", "foto_url": ""},
    {"cespite": "8031000037", "seriale": "S3ARAC001904CBX", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Magazzino", "utente": "DemoRM07", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P, Check Number: AGRK", "destinazione": "Cybertech 2025 Roma", "rda": "RDA 3100158321", "foto_url": ""},
    {"cespite": "8031000007", "seriale": "", "modello": "HP Z1 G9 Tower Special Projects Z1", "ubicazione": "Magazzino", "utente": "Imballato", "password": "Imballato", "os": "", "specifiche": "Tower Special Projects", "destinazione": "Cybertech 2024 Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},
    {"cespite": "8031000011", "seriale": "", "modello": "HP Z1 G9 Tower Special Projects Z1", "ubicazione": "Magazzino", "utente": "Imballato", "password": "Imballato", "os": "", "specifiche": "Tower Special Projects", "destinazione": "Cybertech 2024 Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},
    {"cespite": "8031000030", "seriale": "RZCX7016V3T", "modello": "Telefono Samsung Galaxy S24", "ubicazione": "Stanzino SR", "utente": "Imballato", "password": "/", "os": "Android", "specifiche": "8GB RAM, 256GB Storage, Onyx Black", "destinazione": "Sede Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": "/Telefono Samsung Galaxy S24.jpg"},
    {"cespite": "8031000014", "seriale": "G9RL61FD4P", "modello": "Telefono iPhone 15", "ubicazione": "Stanzino SR", "utente": "Imballato", "password": "/", "os": "iOS", "specifiche": "Smartphone Apple iPhone 15", "destinazione": "Sede Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": "/Telefono iPhone 15.jpg"},
    {"cespite": "8031000005", "seriale": "", "modello": "Monitor HP E27m G4", "ubicazione": "Magazzino", "utente": "/", "password": "/", "os": "", "specifiche": "Monitor conferenza QHD USB-C 27 pollici", "destinazione": "Cybertech 2024 Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},
    {"cespite": "8031000012", "seriale": "", "modello": "Monitor HP E27m G5", "ubicazione": "Magazzino", "utente": "/", "password": "/", "os": "", "specifiche": "Monitor conferenza QHD USB-C 27 pollici", "destinazione": "Cybertech 2024 Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},
    {"cespite": "8031000013", "seriale": "", "modello": "Monitor HP E27m G6", "ubicazione": "Magazzino", "utente": "/", "password": "/", "os": "", "specifiche": "Monitor conferenza QHD USB-C 27 pollici", "destinazione": "Cybertech 2024 Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},
    {"cespite": "8031000015", "seriale": "2536ZBC0CRQ9", "modello": "Webcam USB Logitech BRIO 4K", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Ultra HD 4K, M/N: V-U0040", "destinazione": "Cybertech Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": "/Webcam USB Logitech BRIO 4K.webp"},
    {"cespite": "8031000016", "seriale": "2338LZ531FA9", "modello": "Webcam USB Logitech BRIO 4K", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Ultra HD 4K, P/N: 960-001106", "destinazione": "Cybertech Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": "/Webcam USB Logitech BRIO 4K.webp"},
    {"cespite": "8031000017", "seriale": "2536ZB60D0Y9", "modello": "Webcam USB Logitech BRIO 4K", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Ultra HD 4K, P/N: 960-001106", "destinazione": "Cybertech Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": "/Webcam USB Logitech BRIO 4K.webp"},
    {"cespite": "8031000018", "seriale": "", "modello": "Webcam USB Logitech BRIO 4K", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Ultra HD 4K, M/N: V-U0040", "destinazione": "Cybertech Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": "/Webcam USB Logitech BRIO 4K.webp"},
    {"cespite": "8031000021", "seriale": "00357869859", "modello": "Sistema Jabra PanaCast 50", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Video Bar 180° Panoramic-4K", "destinazione": "Sale Riunioni Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000022", "seriale": "00357892403", "modello": "Sistema Jabra PanaCast 50", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Video Bar 180° Panoramic-4K", "destinazione": "Sale Riunioni Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000023", "seriale": "00357869727", "modello": "Sistema Jabra PanaCast 50", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Video Bar 180° Panoramic-4K", "destinazione": "Sale Riunioni Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000025", "seriale": "6115277", "modello": "Camera Full Frame 4K Nikon D850", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Sensore FX 45.7 MP, 4K UHD", "destinazione": "Showroom / Eventi Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000026", "seriale": "2202747", "modello": "Obiettivo per camera 24x70 Nikon AF-S NIKKOR", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Zoom FX 24-70mm f/2.8E ED VR", "destinazione": "Showroom / Eventi Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000024", "seriale": "S01-3007509-A", "modello": "Speaker Portatile Wireless Sony ULT FIELD 1", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Bluetooth v5.0 Modello SRS-ULT10/HC", "destinazione": "Eventi / Showroom Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000029", "seriale": "S01-1440791-C", "modello": "Speaker Portatile Wireless Sony SRS-XB23", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Bluetooth v5.0 Modello SRS-XB23/BC", "destinazione": "Eventi / Showroom Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000027", "seriale": "KN0039772", "modello": "Microfono Wireless RØDE Wireless GO III", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Sistema microfonico wireless compatto", "destinazione": "Showroom / Eventi Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000028", "seriale": "RODE Interview GO - 000000000309", "modello": "Rode Adattatore per interviste a mano pe", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Impugnatura per Wireless GO", "destinazione": "Showroom / Eventi Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000009", "seriale": "", "modello": "Manfrotto 190X AS kit treppiede in allum", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Kit treppiede professionale in alluminio", "destinazione": "Showroom / Eventi Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000003", "seriale": "", "modello": "FWF-81F-2R-POE-E (Firewall Fortinet)", "ubicazione": "In uso", "utente": "/", "password": "/", "os": "FortiOS", "specifiche": "Firewall di rete FortiWiFi", "destinazione": "Infrastruttura Rete Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},
    {"cespite": "8031000010", "seriale": "S424DFT18000560", "modello": "Fortinet FortiSwitch 424D-FPOE", "ubicazione": "In uso / Magazzino", "utente": "/", "password": "/", "os": "FortiSwitch OS", "specifiche": "Switch PoE a 24 Porte", "destinazione": "Infrastruttura Rete Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},
    {"cespite": "8031000006", "seriale": "", "modello": "Smart TV 42\" 4K Samsung", "ubicazione": "Magazzino", "utente": "/", "password": "/", "os": "Tizen OS", "specifiche": "Display 42 pollici 4K Ultra HD", "destinazione": "Cybertech 2024 Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},
    {"cespite": "8031000020", "seriale": "", "modello": "Monitor Touch ProLite TF5539AS-B1AG", "ubicazione": "Magazzino", "utente": "/", "password": "/", "os": "", "specifiche": "Display interattivo Touchscreen 55 pollici", "destinazione": "Showroom Roma", "rda": "Commessa I222500002_1 (2025)", "foto_url": ""},
    {"cespite": "8031000019", "seriale": "73309", "modello": "Stazione di ricarica USB, 10 Porte, 96W", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "", "specifiche": "Hub caricatore USB 10 porte 96W", "destinazione": "Sede Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": "/Stazione di ricarica USB, 10 Porte, 96W.jpg"},
    {"cespite": "", "seriale": "", "modello": "Cavo adattatore da Display Port a HDMI 4", "ubicazione": "Stanzino SR", "utente": "/", "password": "/", "os": "/", "specifiche": "Adattatore DP a HDMI 4K", "destinazione": "Postazioni Cybertech Roma", "rda": "Commessa I222400004_1 (2024)", "foto_url": ""},

    # --- DISPOSITIVI CYBER (NUOVI_DISPOSITIVI_NON_DOPPIONI_CYBER) ---
    {"cespite": "", "seriale": "8CN2140GF2", "modello": "HP Z2 Mini G5 Workstation (SC2 Client)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Workstation | P/N: 5F056EA#ABZ", "destinazione": "Workstation per SC2 Client", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "RBMRCG006602FJC", "modello": "ASUS Mini PC PN64-E1-B (MCX Client)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Mini PC Desktop | P/N: 90MR00W2", "destinazione": "Mini PC per MCX Client", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "BTDN838003V5", "modello": "Intel NUC kit (Dispatcher MCCR)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Mini PC Desktop | P/N: BLKNUC7i7DNK2E", "destinazione": "Mini PC per Dispatcher MCCR", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "98610454753", "modello": "Microsoft Surface Pro 4", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Tablet | P/N: SU9-00004", "destinazione": "Tablet Microsoft Surface Pro", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "00031", "modello": "Tactical Table (Monitor for GenesiX Client)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Display / Tavolo Tattico", "destinazione": "Tavolo tattico interattivo touchscreen", "rda": "Packing List CYBER", "foto_url": "/Tactical Table.jpg"},
    {"cespite": "", "seriale": "ACCC8E7F537D", "modello": "AXIS Camera V5915", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Telecamera Broadcast | P/N: 0633-001-01", "destinazione": "Telecamera PTZ Broadcast", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "RFCT81LD6WW", "modello": "Samsung Galaxy S22 (for MCX on Cloud)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Smartphone | P/N: 355416331443829", "destinazione": "Smartphone LTE/5G per MCX", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "R5CR609WBRM", "modello": "Samsung Galaxy S21 5G (for RIM-Use Case)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Smartphone | P/N: 352859308173627", "destinazione": "Smartphone 5G per RIM", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "354607079892182", "modello": "Samsung Galaxy S10 (for RIM)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Smartphone | P/N: 806086912846", "destinazione": "Smartphone per RIM", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "760CN20G06D0008", "modello": "RugGear RG760 (for MCX on Cloud)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Smartphone Rugged", "destinazione": "Smartphone Rugged LTE/5G", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "356332280384832", "modello": "CrossCall Core-Z5 (for MCX on Cloud)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Smartphone Rugged", "destinazione": "Smartphone Rugged LTE/5G", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "530322260412", "modello": "i.safe MOBILE 530RG (for RIM)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Smartphone Rugged / ATEX", "destinazione": "Smartphone ATEX Industriale", "rda": "Packing List CYBER", "foto_url": "/i.safe MOBILE 530RG.jpg"},
    {"cespite": "", "seriale": "826TXV5130", "modello": "Motorola TETRA MTP6650 UHF", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Terminale Radio TETRA", "destinazione": "Terminale radio portatile TETRA", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "A0329", "modello": "Puma T3 Plus TETRA DM/410-470 (Unità 1)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Terminale Radio TETRA Leonardo", "destinazione": "Radio portatile TETRA", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "A0330", "modello": "Puma T3 Plus TETRA DM/410-470 (Unità 2)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Terminale Radio TETRA Leonardo", "destinazione": "Radio portatile TETRA", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "14O11A0641", "modello": "Hytera PD785G DMR VHF Radio", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Terminale Radio DMR VHF", "destinazione": "Terminale radio DMR", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "B7910627", "modello": "KENWOOD DMR VHF Radio", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Terminale Radio DMR/NXDN", "destinazione": "Terminale radio portatile", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "871TWRQ927", "modello": "Motorola DMR DP4801E VHF Radio", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Terminale Radio DMR VHF", "destinazione": "Radio portatile Motorola", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "TWG15200036", "modello": "Radio TELOX", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Terminale Radio LTE", "destinazione": "Radio LTE Push-to-Talk", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "A0027", "modello": "DTA Node 470 L/2 C", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Stazione Radio Base TETRA", "destinazione": "Stazione base TETRA Leonardo", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "143633", "modello": "DTA7000 V3LPW121", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Stazione Radio Base DMR", "destinazione": "Stazione base DMR Leonardo", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "4YJ106D2A102E", "modello": "NETGEAR Switch Series 300", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Switch di Rete PoE", "destinazione": "Switch di rete Gigabit PoE", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "S01-1440788-I", "modello": "SONY Extra Bass Speakers (SRS-XB23)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Diffusore Audio Bluetooth", "destinazione": "Diffusore per Tactical Table", "rda": "Packing List CYBER", "foto_url": "/Tactical Table.jpg"},
    {"cespite": "", "seriale": "1836GG00RNG8", "modello": "LOGITECH Speakers Z150 (for MCX Client)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Altoparlanti Audio da scrivania", "destinazione": "Altoparlanti per MCX Client", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "1AAN003578", "modello": "MONACOR Speakers (MKS-26/SW)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Diffusori Audio da parete", "destinazione": "Coppia diffusori acustici", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "G60A0519", "modello": "eAm4000 (Amplificatore Audio)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Amplificatore Audio Leonardo", "destinazione": "Unità amplificatore audio", "rda": "Packing List CYBER", "foto_url": "/eAm4000 (Amplificatore Audio).jpg"},
    {"cespite": "", "seriale": "36120-0052930", "modello": "aAm4000 AC Adapter", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Adattatore Alimentazione AC/DC", "destinazione": "Alimentatore dedicato per eAm4000", "rda": "Packing List CYBER", "foto_url": "/aAm4000 AC Adapter.jpg"},
    {"cespite": "", "seriale": "8030692601188", "modello": "EMPIRE DESK-100 Microphone", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Microfono Desktop a collo d'oca", "destinazione": "Microfono da tavolo", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "A2518", "modello": "Desktop Microphone eAD4000", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Microfono Desktop Leonardo", "destinazione": "Microfono per stazioni di controllo", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "121482", "modello": "PROMEC Power Supply 48 V", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Alimentatore DC 48V", "destinazione": "Alimentatore stabilizzato", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "288000131", "modello": "PROMEC Power Supply 12 V", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Alimentatore DC 12V", "destinazione": "Alimentatore stabilizzato", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "MAA1", "modello": "MOTOROLA Charger", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Caricabatterie Radio da tavolo", "destinazione": "Base di ricarica Motorola", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "14O11G0696", "modello": "Hytera MCU Charger", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Caricabatterie Radio Hytera", "destinazione": "Base di ricarica Hytera", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "1723R", "modello": "KENWOOD Rapid Charger", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Caricabatterie Radio rapido", "destinazione": "Base di ricarica Kenwood", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "270", "modello": "Dummy Load (270)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Strumento RF Carico fittizio", "destinazione": "Test trasmettitori RF", "rda": "Packing List CYBER", "foto_url": ""},
    {"cespite": "", "seriale": "A1377", "modello": "Dummy Load (A1377)", "ubicazione": "Roma / Magazzino", "utente": "", "password": "", "os": "", "specifiche": "Cat: Strumento RF Carico fittizio", "destinazione": "Test trasmettitori RF", "rda": "Packing List CYBER", "foto_url": ""},

    # --- POSTAZIONI EVENTO ICE SIRACUSA ---
    {"cespite": "DIR0038", "seriale": "8CC4102W27", "modello": "HP Pro Mini 400 G9 (Unità 1)", "ubicazione": "Siracusa (Evento ICE)", "utente": "Demo 1", "password": "Marketing2025 (in vigore dal 28/05/2025)", "os": "Windows 11 Pro", "specifiche": "Mini PC Desktop per dimostrazioni", "destinazione": "Postazione mobile evento ICE Siracusa", "rda": "Note Tecniche Andrea", "foto_url": ""},
    {"cespite": "DIR0039", "seriale": "8CC4102W28", "modello": "HP Pro Mini 400 G9 (Unità 2)", "ubicazione": "Siracusa (Evento ICE)", "utente": "Demo 2", "password": "Marketing2025 (in vigore dal 28/05/2025)", "os": "Windows 11 Pro", "specifiche": "Mini PC Desktop per dimostrazioni", "destinazione": "Postazione mobile evento ICE Siracusa", "rda": "Note Tecniche Andrea", "foto_url": ""}
]

# Solo le vere licenze software applicative (ZERO SISTEMI OPERATIVI)
LICENZE_APPLICATIVE = [
    {"seriale_macchina": "8CC4102W27", "nome_software": "Microsoft Office", "tipologia": "Produttività / Office Suite", "tipo_licenza": "Licenza Account Office", "modello_macchina": "HP Pro Mini 400 G9 (Unità 1)", "locazione": "Siracusa (Evento ICE)", "account": "Demo 1 (demoelettra1234@gmail.com)", "password": "Marketing2025 (in vigore dal 28/05/2025)", "note": "Postazione mobile ICE", "fonte": "Note Tecniche Andrea"},
    {"seriale_macchina": "8CC4102W28", "nome_software": "Microsoft Office", "tipologia": "Produttività / Office Suite", "tipo_licenza": "Licenza Account Office", "modello_macchina": "HP Pro Mini 400 G9 (Unità 2)", "locazione": "Siracusa (Evento ICE)", "account": "Demo 2 (demoelettra1234@gmail.com)", "password": "Marketing2025 (in vigore dal 28/05/2025)", "note": "Postazione mobile ICE", "fonte": "Note Tecniche Andrea"},
    {"seriale_macchina": "8CC4102W27", "nome_software": "Scudo Cyber", "tipologia": "Sicurezza / Endpoint Security", "tipo_licenza": "Licenza Proprietaria Leonardo", "modello_macchina": "HP Pro Mini 400 G9 (Unità 1)", "locazione": "Siracusa (Evento ICE)", "account": "Demo 1", "password": "N/A (Servizio gestito)", "note": "Sicurezza endpoint", "fonte": "Note Tecniche Andrea"},
    {"seriale_macchina": "8CC4102W28", "nome_software": "Scudo Cyber", "tipologia": "Sicurezza / Endpoint Security", "tipo_licenza": "Licenza Proprietaria Leonardo", "modello_macchina": "HP Pro Mini 400 G9 (Unità 2)", "locazione": "Siracusa (Evento ICE)", "account": "Demo 2", "password": "N/A (Servizio gestito)", "note": "Sicurezza endpoint", "fonte": "Note Tecniche Andrea"},
    {"seriale_macchina": "CZC4027KWK", "nome_software": "CyberSolution + Codex", "tipologia": "Suite Dimostrativa / Cyber", "tipo_licenza": "Licenza Suite CyberSolution / Codex", "modello_macchina": "HP Z2 SFF G9 Workstation", "locazione": "Roma", "account": "Service 02", "password": "Leonardo.1", "note": "Postazione Cybertech 2024", "fonte": "Packing List CYBER / Note Andrea"},
    {"seriale_macchina": "S3ARAC001903P8B", "nome_software": "Cyber Solution (Client)", "tipologia": "Applicativo Client / Cyber", "tipo_licenza": "Licenza Client Cyber Solution", "modello_macchina": "ASUS NUC 13 i7 (NUC13ANH)", "locazione": "Roma", "account": "DemoRM03", "password": "Leonardo.1", "note": "Cybertech 2025", "fonte": "Packing List CYBER / Note Andrea"},
    {"seriale_macchina": "00031", "nome_software": "GenesiX Client", "tipologia": "Applicativo Tattico Touchscreen", "tipo_licenza": "Licenza Client GenesiX", "modello_macchina": "Tactical Table", "locazione": "Roma", "account": "GenesiX Client", "password": "N/A", "note": "Client per tavolo tattico", "fonte": "Packing List CYBER"},
    {"seriale_macchina": "RBMRCG006602FJC", "nome_software": "MCX Client (Mission Critical Services)", "tipologia": "Comunicazioni Mission-Critical", "tipo_licenza": "Licenza Client MCX / MCPTT", "modello_macchina": "ASUS Mini PC PN64-E1-B", "locazione": "Roma", "account": "MCX Client", "password": "", "note": "Client Push-to-Talk MCX", "fonte": "Packing List CYBER"},
    {"seriale_macchina": "BTDN838003V5", "nome_software": "Dispatcher MCCR", "tipologia": "Centrale Operativa Radio", "tipo_licenza": "Licenza Dispatcher MCCR", "modello_macchina": "Intel NUC kit", "locazione": "Roma", "account": "Dispatcher MCCR", "password": "", "note": "Console Dispatcher Radio/IP", "fonte": "Packing List CYBER"}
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

    # Ricarica licenze applicative senza toccare l'hardware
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

    # Se l'inventario è vuoto, inserisci tutti i beni
    c.execute("SELECT COUNT(*) FROM inventario")
    if c.fetchone()[0] == 0:
        for a in ASSET_INIZIALI:
            c.execute("""
                INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                a.get("cespite", ""), a.get("seriale", ""), a.get("modello", ""), a.get("ubicazione", ""),
                "29/09/2026", a.get("utente", ""), a.get("password", ""), a.get("os", ""),
                a.get("specifiche", ""), a.get("destinazione", ""), a.get("rda", ""), a.get("foto_url", "")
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

# Serve immagini direttamente dal repo senza generare conflitti sulle rotte API
@app.get("/foto/{nome_file}")
def servi_foto(nome_file: str):
    if os.path.exists(nome_file):
        return FileResponse(nome_file)
    p_img = os.path.join(IMG_DIR, nome_file)
    if os.path.exists(p_img):
        return FileResponse(p_img)
    raise HTTPException(status_code=404)
