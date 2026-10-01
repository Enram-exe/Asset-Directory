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

DISPOSITIVI_INIZIALI = [
    # --- LAURENTINA / ROMA ---
    {"cespite": "8031000000", "seriale": "CZC4317KVK", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "RDA: 3100139811 | OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    {"cespite": "8031000002", "seriale": "CZC4317KVJ", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM1", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "RDA: 3100139811 | OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    {"cespite": "8031000001", "seriale": "CZC4027KWK", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Service 02", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "i7-13700, 32GB RAM", "destinazione": "Cybertech 2024", "rda": "RDA: Note Andrea | OdA: 8000278091", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "8031000031", "seriale": "CZC3118DC4", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM2", "password": "Leonardo.1", "os": "Windows 10", "specifiche": "Non specificato", "destinazione": "Cybertech 2024", "rda": "RDA: Note Andrea | OdA: 8000278091", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "8031000032", "seriale": "CZC4027KWJ", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Service 01", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "i7-13700, 32GB RAM", "destinazione": "Cybertech 2024", "rda": "RDA: Note Andrea | OdA: 8000278091", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "8031000004", "seriale": "HYQMF64", "modello": "Laptop Dell Alienware M16 R2", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM3", "password": "Leonardo.1", "os": "Windows 10", "specifiche": "Ultra 7 155H, 32GB RAM", "destinazione": "Sede Roma", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/Dell Alienware M16 R2.jpg"},
    {"cespite": "8031000008", "seriale": "FG3TSB4", "modello": "Dell Alienware M16 R2", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Ultra 7 155H, 16GB RAM", "destinazione": "Sede Roma", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/Dell Alienware M16 R2.jpg"},
    {"cespite": "8031000033", "seriale": "S3ARAC001903P8B", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM03", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P", "destinazione": "Cybertech 2025", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/ASUS NUC 13 Pro Kit (NUC13ANH).jpg"},
    {"cespite": "8031000034", "seriale": "S3ARAC001885RJN", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM04", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P", "destinazione": "Cybertech 2025", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/ASUS NUC 13 Pro Kit (NUC13ANH).jpg"},
    {"cespite": "8031000035", "seriale": "S3ARAC00190079F", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM05", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P", "destinazione": "Cybertech 2025", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/ASUS NUC 13 Pro Kit (NUC13ANH).jpg"},
    {"cespite": "8031000036", "seriale": "S3ARAC001874R6J", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM06", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P", "destinazione": "Cybertech 2025", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/ASUS NUC 13 Pro Kit (NUC13ANH).jpg"},
    {"cespite": "8031000037", "seriale": "S3ARAC001904CBX", "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM07", "password": "Leonardo.1", "os": "Win 11 Home", "specifiche": "i7-1360P", "destinazione": "Cybertech 2025", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/ASUS NUC 13 Pro Kit (NUC13ANH).jpg"},
    {"cespite": "8031000007", "seriale": "N/A-0007", "modello": "HP Z1 G9 Tower Special Projects Z1", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Imballato", "password": "Imballato", "os": "", "specifiche": "Tower Special Projects", "destinazione": "Cybertech 2024", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/HP Z1 G9 Tower Special Projects Z1.jpg"},
    {"cespite": "8031000011", "seriale": "N/A-0011", "modello": "HP Z1 G9 Tower Special Projects Z1", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Imballato", "password": "Imballato", "os": "", "specifiche": "Tower Special Projects", "destinazione": "Cybertech 2024", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/HP Z1 G9 Tower Special Projects Z1.jpg"},
    {"cespite": "8031000030", "seriale": "RZCX7016V3T", "modello": "Telefono Samsung Galaxy S24", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Imballato", "password": "/", "os": "Android", "specifiche": "8GB RAM, 256GB Storage", "destinazione": "Sede Roma", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Telefono Samsung Galaxy S24.jpg"},
    {"cespite": "8031000014", "seriale": "G9RL61FD4P", "modello": "Telefono iPhone 15", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Imballato", "password": "/", "os": "iOS", "specifiche": "Apple iPhone 15", "destinazione": "Sede Roma", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Telefono iPhone 15.jpg"},
    {"cespite": "8031000005", "seriale": "N/A-0005", "modello": "Monitor HP E27m G4", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Monitor 27 QHD con webcam", "destinazione": "Cybertech 2024", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Monitor HP E27m G4.jpg"},
    {"cespite": "8031000012", "seriale": "N/A-0012", "modello": "Monitor HP E27m G5", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Monitor 27 QHD con webcam", "destinazione": "Cybertech 2024", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Monitor HP E27m G4.jpg"},
    {"cespite": "8031000013", "seriale": "N/A-0013", "modello": "Monitor HP E27m G6", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Monitor 27 QHD con webcam", "destinazione": "Cybertech 2024", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Monitor HP E27m G4.jpg"},
    {"cespite": "8031000015", "seriale": "2536ZBC0CRQ9", "modello": "Webcam USB Logitech BRIO 4K", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Ultra HD 4K", "destinazione": "Cybertech Roma", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Webcam USB Logitech BRIO 4K.webp"},
    {"cespite": "8031000016", "seriale": "2338LZ531FA9", "modello": "Webcam USB Logitech BRIO 4K", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Ultra HD 4K", "destinazione": "Cybertech Roma", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Webcam USB Logitech BRIO 4K.webp"},
    {"cespite": "8031000017", "seriale": "2536ZB60D0Y9", "modello": "Webcam USB Logitech BRIO 4K", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Ultra HD 4K", "destinazione": "Cybertech Roma", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Webcam USB Logitech BRIO 4K.webp"},
    {"cespite": "8031000018", "seriale": "N/A-0018", "modello": "Webcam USB Logitech BRIO 4K", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Ultra HD 4K", "destinazione": "Cybertech Roma", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Webcam USB Logitech BRIO 4K.webp"},
    {"cespite": "8031000021", "seriale": "00357869859", "modello": "Sistema Jabra PanaCast 50", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Video Bar 180° 4K", "destinazione": "Sale Riunioni", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Sistema Jabra PanaCast 50.webp"},
    {"cespite": "8031000022", "seriale": "00357892403", "modello": "Sistema Jabra PanaCast 50", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Video Bar 180° 4K", "destinazione": "Sale Riunioni", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Sistema Jabra PanaCast 50.webp"},
    {"cespite": "8031000023", "seriale": "00357869727", "modello": "Sistema Jabra PanaCast 50", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Video Bar 180° 4K", "destinazione": "Sale Riunioni", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Sistema Jabra PanaCast 50.webp"},
    {"cespite": "8031000025", "seriale": "6115277", "modello": "Camera Full Frame 4K Nikon D850", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Sensore FX 45.7 MP", "destinazione": "Showroom", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Camera Full Frame 4K Nikon D850.webp"},
    {"cespite": "8031000026", "seriale": "2202747", "modello": "Obiettivo per camera 24x70 Nikon AF-S NIKKOR", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Zoom FX 24-70mm f/2.8", "destinazione": "Showroom", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Obiettivo per camera 24x70 Nikon AF-S NIKKOR.jpg"},
    {"cespite": "8031000024", "seriale": "S01-3007509-A", "modello": "Speaker Portatile Wireless Sony ULT FIELD 1", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Bluetooth v5.0", "destinazione": "Eventi Showroom", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Speaker Portatile Wireless Sony ULT FIELD 1.jpg"},
    {"cespite": "8031000029", "seriale": "S01-1440791-C", "modello": "Speaker Portatile Wireless Sony SRS-XB23", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Bluetooth v5.0", "destinazione": "Eventi Showroom", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Speaker Portatile Wireless Sony SRS-XB23.jpg"},
    {"cespite": "8031000027", "seriale": "KN0039772", "modello": "Microfono Wireless RØDE Wireless GO III", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Wireless GO III Black", "destinazione": "Showroom", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Microfono Wireless RØDE Wireless GO III.webp"},
    {"cespite": "8031000028", "seriale": "RODE Interview GO", "modello": "Rode Adattatore per interviste a mano", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Impugnatura trasmettitore", "destinazione": "Showroom", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Rode Adattatore per interviste a mano.jpg"},
    {"cespite": "8031000009", "seriale": "N/A-0009", "modello": "Manfrotto 190X AS kit treppiede in allum", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Treppiede in alluminio", "destinazione": "Showroom", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Manfrotto 190X AS kit treppiede in allum.webp"},
    {"cespite": "8031000003", "seriale": "N/A-0003", "modello": "FWF-81F-2R-POE-E (Firewall Fortinet)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "FortiOS", "specifiche": "Firewall FortiWiFi PoE", "destinazione": "Infrastruttura Rete", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/FWF-81F-2R-POE-E (Firewall Fortinet).webp"},
    {"cespite": "8031000010", "seriale": "S424DFT18000560", "modello": "Fortinet FortiSwitch 424D-FPOE", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "FortiSwitch", "specifiche": "Switch PoE 24 Porte", "destinazione": "Infrastruttura Rete", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Fortinet FortiSwitch 424D-FPOE.webp"},
    {"cespite": "8031000006", "seriale": "N/A-0006", "modello": "Smart TV 42 4K Samsung", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Tizen", "specifiche": "Display 42 4K UHD", "destinazione": "Cybertech 2024", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Smart TV 42 4K Samsung.jpg"},
    {"cespite": "8031000020", "seriale": "73309", "modello": "Monitor Touch ProLite TF5539AS-B1AG", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Touchscreen 55 iiama", "destinazione": "Showroom", "rda": "RDA: Commessa I222500002_1 | OdA: 8000297495", "foto_url": "/Monitor Touch ProLite TF5539AS-B1AG.jpg"},
    {"cespite": "8031000019", "seriale": "73309-10", "modello": "Stazione di ricarica USB, 10 Porte, 96W", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "", "specifiche": "Hub caricatore USB 96W", "destinazione": "Sede Roma", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Stazione di ricarica USB, 10 Porte, 96W.jpg"},
    {"cespite": "DIR0039", "seriale": "N/A-0039", "modello": "Cavo adattatore da Display Port a HDMI 4", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Adattatore DP a HDMI 4K", "destinazione": "Postazioni Cybertech", "rda": "RDA: Commessa I222400004_1 | OdA: 8000278091", "foto_url": "/Cavo adattatore da Display Port a HDMI 4.webp"},
    {"cespite": "DIR0040", "seriale": "8CN2140GF2", "modello": "HP Z2 Mini G5 Workstation", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Workstation SC2 Client", "destinazione": "Packing List CYBER", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "DIR0041", "seriale": "RBMRCG006602FJC", "modello": "ASUS Mini PC PN64", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "MCX Client", "password": "", "os": "Windows 11", "specifiche": "Mini PC ASUS PN64", "destinazione": "MCX Client", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/ASUS MINI PC PN64-bb7004MDE.jpg"},
    {"cespite": "DIR0042", "seriale": "BTDN838003V5", "modello": "Intel NUC kit", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Dispatcher", "password": "", "os": "Windows 11", "specifiche": "Intel NUC Dispatcher", "destinazione": "Dispatcher MCCR", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/ASUS NUC 13 Pro Kit (NUC13ANH).jpg"},
    {"cespite": "DIR0043", "seriale": "98610454753", "modello": "Microsoft Surface Pro 4", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Tablet Microsoft", "destinazione": "Packing List CYBER", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 4.png"},
    {"cespite": "DIR0044", "seriale": "00031", "modello": "Tactical Table", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "GenesiX", "password": "", "os": "Win 11", "specifiche": "Tavolo interattivo touchscreen", "destinazione": "GenesiX Client", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Tactical Table.jpg"},
    {"cespite": "DIR0045", "seriale": "ACCC8E7F537D", "modello": "AXIS Camera V5915", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Telecamera Broadcast PTZ", "destinazione": "Packing List CYBER", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/AXIS Camera V5915.jpg"},
    {"cespite": "DIR0046", "seriale": "RFCT81LD6WW", "modello": "Samsung Galaxy S22", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone LTE/5G", "destinazione": "MCX Cloud", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Samsung Galaxy S22"},
    {"cespite": "DIR0047", "seriale": "R5CR609WBRM", "modello": "Samsung Galaxy S21 5G", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone 5G", "destinazione": "RIM-Use Case", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Samsung Galaxy S21.jpg"},
    {"cespite": "DIR0048", "seriale": "354607079892182", "modello": "Samsung Galaxy S10", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone Samsung", "destinazione": "RIM", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Samsung Galaxy S10.jpg"},
    {"cespite": "DIR0049", "seriale": "760CN20G06D0008", "modello": "RugGear RG760", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone Rugged", "destinazione": "MCX Cloud", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/RugGear RG760.jpg"},
    {"cespite": "DIR0050", "seriale": "356332280384832", "modello": "CrossCall Core-Z5", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone Rugged 5G", "destinazione": "MCX Cloud", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/CrossCall Core-Z5.jpg"},
    {"cespite": "DIR0051", "seriale": "530322260412", "modello": "i.safe MOBILE 530RG", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone ATEX", "destinazione": "RIM", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/i.safe MOBILE 530RG.jpg"},
    {"cespite": "DIR0052", "seriale": "826TXV5130", "modello": "Motorola TETRA MTP6650 UHF", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Terminale TETRA", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Motorola TETRA MTP6650 UHF.jpg"},
    {"cespite": "DIR0053", "seriale": "A0329", "modello": "Puma T3 Plus TETRA", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Terminale TETRA Leonardo", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Puma T3 Plus TETRA DM410-470.jpg"},
    {"cespite": "DIR0055", "seriale": "14O11A0641", "modello": "Hytera PD785G DMR VHF Radio", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Radio DMR VHF", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Hytera PD785G DMR VHF Radio.jpg"},
    {"cespite": "DIR0056", "seriale": "B7910627", "modello": "KENWOOD DMR VHF Radio", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Radio DMR VHF", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/KENWOOD DMR VHF Radio.png"},
    {"cespite": "DIR0057", "seriale": "871TWRQ927", "modello": "Motorola DMR DP4801E VHF Radio", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Radio DMR VHF", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Motorola DMR DP4801E VHF Radio.jpg"},
    {"cespite": "DIR0058", "seriale": "TWG15200036", "modello": "Radio TELOX", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Radio PoC LTE", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Radio TELOX.jpg"},
    {"cespite": "DIR0059", "seriale": "A0027", "modello": "DTA Node 470 L/2 C", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Stazione Base TETRA", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/DTA Node 470 L2 C.jpg"},
    {"cespite": "DIR0060", "seriale": "143633", "modello": "DTA7000 V3LPW121", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Stazione Base DMR", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/DTA7000 V3LPW121.jpg"},
    {"cespite": "DIR0061", "seriale": "4YJ106D2A102E", "modello": "NETGEAR Switch Series 300", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Switch PoE", "destinazione": "Rete", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/NETGEAR Switch Series 300.jpg"},
    {"cespite": "DIR0062", "seriale": "S01-1440788-I", "modello": "SONY Extra Bass Speakers", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Diffusore Bluetooth", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Speaker Portatile Wireless Sony SRS-XB23.jpg"},
    {"cespite": "DIR0063", "seriale": "1836GG00RNG8", "modello": "LOGITECH Speakers Z150", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Altoparlanti stereo", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/LOGITECH Speakers Z150.jpg"},
    {"cespite": "DIR0064", "seriale": "1AAN003578-1", "modello": "MONACOR Speakers", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Diffusori da parete", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/MONACOR Speakers (MKS-26SW).jpg"},
    {"cespite": "DIR0066", "seriale": "G60A0519", "modello": "eAm4000 (Amplificatore Audio)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Amplificatore Audio", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/eAm4000 (Amplificatore Audio).jpg"},
    {"cespite": "DIR0067", "seriale": "36120-0052930", "modello": "aAm4000 AC Adapter", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Alimentatore AC/DC", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/aAm4000 AC Adapter.jpg"},
    {"cespite": "DIR0068", "seriale": "8030692601188", "modello": "EMPIRE DESK-100 Microphone", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Microfono da tavolo", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Desktop Microphone eAD4000.jpg"},
    {"cespite": "DIR0069", "seriale": "A2518", "modello": "Desktop Microphone eAD4000", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Microfono Leonardo", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Desktop Microphone eAD4000.jpg"},
    {"cespite": "DIR0070", "seriale": "121482", "modello": "PROMEC Power Supply 48 V", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Alimentatore DC 48V", "destinazione": "Power", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/PROMEC Power Supply 12 V.jpg"},
    {"cespite": "DIR0071", "seriale": "288000131", "modello": "PROMEC Power Supply 12 V", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Alimentatore DC 12V", "destinazione": "Power", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/PROMEC Power Supply 12 V.jpg"},
    {"cespite": "DIR0072", "seriale": "MAA1", "modello": "MOTOROLA Charger", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Caricabatterie Motorola", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/MOTOROLA Charger.jpg"},
    {"cespite": "DIR0073", "seriale": "14O11G0696", "modello": "Hytera MCU Charger", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Caricabatterie Hytera", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Hytera MCU Charger.jpg"},
    {"cespite": "DIR0074", "seriale": "1723R", "modello": "KENWOOD Rapid Charger", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Caricatore Kenwood", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/KENWOOD Rapid Charger.jpeg"},
    {"cespite": "DIR0075", "seriale": "270", "modello": "Dummy Load", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Carico fittizio RF", "destinazione": "RF", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Dummy Load.jpg"},
    {"cespite": "DIR0077", "seriale": "ACT1250-ALW", "modello": "Alienware Aurora ACT1250", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Magazzino", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Desktop Gaming", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Alienware Aurora ACT1250.jpg"},
    {"cespite": "DIR0078", "seriale": "244G9V1A3470", "modello": "Grandstream GXV-3470", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "VoIP", "password": "/", "os": "Android", "specifiche": "IP Video Phone 7", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Grandstream GXV-3470.jpg"},
    {"cespite": "DIR0079", "seriale": "R5CT9056XCV", "modello": "Galaxy XCover6 Pro Ent. Edition", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Imballato", "password": "/", "os": "Android", "specifiche": "Rugged 5G", "destinazione": "Mobile", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Galaxy XCover6 Pro Ent. Edition.jpg"},
    {"cespite": "DIR0080", "seriale": "3CQ1420P34", "modello": "hp p34hc g4", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Display Ultrawide 34", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/hp p34hc g4.jpg"},
    {"cespite": "DIR0081", "seriale": "CZC3411SFF", "modello": "HP Pro SFF 400 G9", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Desktop SFF", "destinazione": "Ufficio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/HP Pro SFF 400 G9.jpg"},
    {"cespite": "DIR0082", "seriale": "CZC2489IDS", "modello": "HP Z2 Mini G9 P IDS", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Mini Workstation", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/HP Z2 Mini G9 P IDS.jpg"},
    {"cespite": "DIR0083", "seriale": "RBMRCG006602FJC", "modello": "ASUS MINI PC PN64", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "MCX", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Mini PC PN64", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/ASUS MINI PC PN64-bb7004MDE.jpg"},
    {"cespite": "DIR0084", "seriale": "S3ARAC001875R6J", "modello": "Asus Nuc 13 i7-1360P", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "NUC Kit i7", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Asus Nuc 13 I7-1360P.jpg"},
    {"cespite": "DIR0085", "seriale": "KVM4K-8P-2024", "modello": "KVM-Switch", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "KVM HDMI/USB", "destinazione": "Regia", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/KVM-Switch.jpg"},
    {"cespite": "DIR0086", "seriale": "012398457153", "modello": "Microsoft Surface Pro 10 for Business", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Tablet Touch", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 10 for Business.jpg"},
    {"cespite": "DIR0087", "seriale": "10000000d8b4e7a1", "modello": "Raspberry Pi 5 8GB single-board computer", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Admin", "password": "/", "os": "Linux", "specifiche": "SBC Pi 5", "destinazione": "Lab", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Raspberry Pi 5 8GB single-board computer.jpg"},
    {"cespite": "DIR0088", "seriale": "R5AW70BUDS3", "modello": "Samsung Galaxy Buds3", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Imballato", "password": "/", "os": "/", "specifiche": "Auricolari ANC", "destinazione": "Accessori", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Samsung Galaxy Buds3.jpg"},
    {"cespite": "DIR0089", "seriale": "TH-A4-98412", "modello": "Stampante termica A4", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Stampante termica", "destinazione": "Mobile", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Stampante termica A4.jpg"},
    {"cespite": "DIR0090", "seriale": "8CC4102W27", "modello": "HP Pro Mini 400 G9", "ubicazione": "Siracusa", "ultima_rilevazione": "01/10/2026", "utente": "Demo 1", "password": "Marketing2025", "os": "Win 11", "specifiche": "Mini PC ICE", "destinazione": "Siracusa", "rda": "RDA: Note Andrea | OdA: 8000308445", "foto_url": "/HP Pro Mini 400 G9 mini desktop.jpg"},
    {"cespite": "DIR0092", "seriale": "RBMRCG006527BU8", "modello": "ASUS Mini PC PN64-E1", "ubicazione": "Chieti", "ultima_rilevazione": "01/10/2026", "utente": "codexuser", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Mini PC Showroom Chieti", "destinazione": "Chieti", "rda": "RDA: Inventario | OdA: 8000278091", "foto_url": "/ASUS MINI PC PN64-bb7004MDE.jpg"},

    # --- MATERIALI AGGIUNTI DA GENOVA E CHIETI ---
    {"cespite": "GEN-01", "seriale": "RF8HB3N0TBF", "modello": "Smart Phone SAMSUNG Galaxy S7 edge", "ubicazione": "Genova", "ultima_rilevazione": "01/10/2026", "utente": "Claudio Rando", "password": "/", "os": "Android", "specifiche": "Smartphone Demo Genova", "destinazione": "Genova", "rda": "RDA: 3.100022e+09 | OdA: 8.000043e+09", "foto_url": ""},
    {"cespite": "GEN-02", "seriale": "4X1GB22", "modello": "PC DELL INSIDE OPTPLEX 9020", "ubicazione": "Genova", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Win", "specifiche": "Optiplex 9020", "destinazione": "Genova", "rda": "RDA: 1188308", "foto_url": ""},
    {"cespite": "GEN-03", "seriale": "BBA44F040258", "modello": "IP Camera Axis Q1798-LE", "ubicazione": "Genova", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Axis Q1798-LE", "destinazione": "Genova", "rda": "RDA: -", "foto_url": ""},
    {"cespite": "CHI-01", "seriale": "4123115010103730", "modello": "YEALINK VOIP PHONE SIP-T23G", "ubicazione": "Chieti", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "VoIP Phone Chieti", "destinazione": "Chieti", "rda": "RDA: 3.100079e+09 | OdA: 8.000164e+09", "foto_url": ""},
    {"cespite": "CHI-02", "seriale": "FTP20002873", "modello": "FORTISWITCH-424D-FPOE", "ubicazione": "Chieti", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "FortiOS", "specifiche": "Switch 24 porte PoE", "destinazione": "Chieti", "rda": "RDA: -", "foto_url": ""},
    {"cespite": "CHI-03", "seriale": "C26NJ13", "modello": "DELL Precision 5820", "ubicazione": "Chieti", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Workstation Dell Precision", "destinazione": "Chieti", "rda": "RDA: -", "foto_url": ""},

    # --- FIRENZE ---
    {"cespite": "CONSUMO-419", "seriale": "20NFJRAN62A7D68C", "modello": "Grandstream GXV-3470", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "Showroom", "password": "/", "os": "Android", "specifiche": "IP Video Phone", "destinazione": "TB EXPO Firenze", "rda": "RDA: 3100131774 | OdA: 8000278091", "foto_url": "/Grandstream GXV-3470.jpg"},
    {"cespite": "CONSUMO-420", "seriale": "20NFJRAN62A7D4EC", "modello": "Grandstream GXV-3480", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "Showroom", "password": "/", "os": "Android", "specifiche": "IP Video Phone", "destinazione": "TB EXPO Firenze", "rda": "RDA: 3100131774 | OdA: 8000278091", "foto_url": "/Grandstream GXV-3480.jpg"},
    {"cespite": "CONSUMO-438", "seriale": "N/A-438", "modello": "VERBATIM SHARE MY SCREEN USB-C", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "/", "os": "/", "specifiche": "Materiale consumo", "destinazione": "TB EXPO Firenze", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/Cavo adattatore da Display Port a HDMI 4.webp"},
    {"cespite": "CONSUMO-440", "seriale": "RBM", "modello": "ASUS MINI PC PN64-bb7004MDE", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Mini PC Showroom", "destinazione": "TB EXPO Firenze", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/ASUS MINI PC PN64-bb7004MDE.jpg"},
    {"cespite": "CAPEX N.", "seriale": "0E36D8K242436P", "modello": "SURFACE PRO COVERS", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "/", "os": "/", "specifiche": "Cover protettive", "destinazione": "TB EXPO Firenze", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 4.png"},
    {"cespite": "CAPEX N.", "seriale": "BK33BXX24203M4", "modello": "SURFACE PRO 10 for Business", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "TB EXPO", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Tablet aziendale", "destinazione": "TB EXPO Firenze", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 10 for Business.jpg"},
    {"cespite": "CONSUMO-455", "seriale": "N/A-455", "modello": "Adattatore Wifi Hamlet", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Materiale consumo", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": ""},
    {"cespite": "CONSUMO-462", "seriale": "N/A-462", "modello": "SSD M2 Portable Kingston", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Storage portatile", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": ""},
    {"cespite": "CONSUMO-467", "seriale": "N/A-467", "modello": "Hub multiplo USB", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Hub USB consumo", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": "/Stazione di ricarica USB, 10 Porte, 96W.jpg"},
    {"cespite": "CAPEX-478", "seriale": "N/A-478", "modello": "HP Z2 Mini G9 P IDS", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Mini Workstation", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000308171", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "CAPEX-481", "seriale": "S01-30070508-9", "modello": "Cassa Bluetooth Sony", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Cassa audio portatile", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Speaker Portatile Wireless Sony SRS-XB23.jpg"},
    {"cespite": "CAPEX-482", "seriale": "RFAY61EJ7DE", "modello": "Samsung Galaxy Buds3", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Auricolari wireless", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Samsung Galaxy Buds3.jpg"},
    {"cespite": "CAPEX-486", "seriale": "352681306874927", "modello": "Galaxy XCover6 Pro Ent. Edition", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Android", "specifiche": "Smartphone rugged", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000335764", "foto_url": "/Galaxy XCover6 Pro Ent. Edition.jpg"},
    {"cespite": "CONSUMO-492", "seriale": "N/A-492", "modello": "Asus Nuc 13 I7-1360P", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Mini PC Asus Nuc", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000335764", "foto_url": "/Asus Nuc 13 I7-1360P.jpg"},
    {"cespite": "CONSUMO-497", "seriale": "N/A-497", "modello": "STAMPANTE PORTATILE TERMICA A4", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Stampante termica portatile", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000335764", "foto_url": "/Stampante termica A4.jpg"},
    {"cespite": "CONSUMO-533", "seriale": "N/A-533", "modello": "KVM-Switch", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "KVM Switch", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/KVM-Switch.jpg"},
    {"cespite": "CONSUMO-537", "seriale": "N/A-537", "modello": "Raspberry Pi 5 8GB", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Linux", "specifiche": "SBC Raspberry Pi 5", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Raspberry Pi 5 8GB single-board computer.jpg"}
]

LICENZE_INIZIALI = [
    {"seriale_macchina": "BK33BXX24203M4", "nome_software": "Microsoft Office", "tipologia": "Produttività", "tipo_licenza": "Licenza Account", "modello_macchina": "SURFACE PRO 10 for Business", "locazione": "Firenze", "account": "Demo Firenze", "password": "Marketing2025", "note": "Postazione Showroom Firenze", "fonte": "OdA 8000308445"},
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

    c.execute("SELECT COUNT(*) FROM licenze")
    if c.fetchone()[0] == 0:
        for d in LICENZE_INIZIALI:
            c.execute("INSERT INTO licenze (seriale_macchina, nome_software, tipologia, tipo_licenza, modello_macchina, locazione, account, password, note, fonte) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (d["seriale_macchina"], d["nome_software"], d["tipologia"], d["tipo_licenza"], d["modello_macchina"], d["locazione"], d["account"], d["password"], d["note"], d["fonte"]))
        conn.commit()

    c.execute("SELECT COUNT(*) FROM inventario")
    if c.fetchone()[0] == 0:
        for a in DISPOSITIVI_INIZIALI:
            c.execute("INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (a.get("cespite"), a.get("seriale"), a.get("modello"), a.get("ubicazione"), a.get("ultima_rilevazione"), a.get("utente"), a.get("password"), a.get("os"), a.get("specifiche"), a.get("destinazione"), a.get("rda"), a.get("foto_url")))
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

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8">
  <title>Asset & Hardware Directory</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>.cursor-grab { cursor: grab; } .cursor-grabbing { cursor: grabbing; }</style>
</head>
<body class="bg-slate-100 text-slate-800 min-h-screen">

  <div id="toastSuccess" style="display: none; position: fixed; top: 20px; right: 20px; z-index: 9999;" class="bg-emerald-600 text-white px-5 py-3 rounded-xl shadow-2xl flex items-center gap-3 border border-emerald-400">
    <div>
      <div id="toastTitle" class="font-bold text-sm">Operazione completata</div>
      <div id="toastMessage" class="text-xs text-emerald-100">Modifiche salvate con successo!</div>
    </div>
  </div>

  <nav class="bg-slate-900 text-white p-4 shadow">
    <div class="max-w-5xl mx-auto flex justify-between items-center">
      <div class="font-bold text-lg tracking-wide">Hardware & Software Directory (Laurentina, Firenze, Chieti, Siracusa, Genova)</div>
      <div id="authStatus"><button onclick="openLoginModal()" class="bg-blue-600 hover:bg-blue-700 text-xs px-3 py-1.5 rounded font-semibold transition">🔒 Login Admin</button></div>
    </div>
  </nav>

  <div class="max-w-5xl mx-auto p-6">
    <!-- BARRA PULITA CON ESPORTAZIONE A COMPARSA -->
    <div class="mb-6 bg-white rounded-xl p-4 shadow-sm border flex justify-between items-center gap-3">
      <div id="pannelloSelezione" class="hidden flex items-center gap-4 bg-blue-900 text-white px-4 py-2 rounded-lg shadow">
        <label class="flex items-center gap-2 text-xs font-bold cursor-pointer select-none">
          <input type="checkbox" id="selectAllCheckbox" onclick="toggleSelezionaTutti(this)" class="w-4 h-4 rounded text-emerald-500 cursor-pointer">
          <span class="uppercase">SELEZIONA TUTTI</span>
        </label>
        <span id="counterSelezionati" class="text-xs bg-emerald-600 px-2.5 py-1 rounded-full font-bold">0 selezionati</span>
        <button onclick="esportaExcelSelezionati()" class="bg-emerald-600 hover:bg-emerald-700 text-white text-xs px-4 py-1.5 rounded-lg font-bold">⬇️ Conferma e Scarica</button>
      </div>
      <div>
        <button id="btnAttivaSelezione" onclick="attivaModalitaSelezione()" class="bg-emerald-600 hover:bg-emerald-700 text-white text-xs px-5 py-2.5 rounded-lg font-bold shadow-md transition uppercase tracking-wider">📊 Esporta Excel / CSV</button>
      </div>
    </div>

    <!-- RICERCA E FILTRO ORDINA PER -->
    <div class="bg-white rounded-xl shadow-sm border p-6 mb-6">
      <h1 class="text-xl font-bold mb-3 text-slate-900">Ricerca Asset Hardware & Licenze</h1>
      <div class="flex flex-col md:flex-row gap-3">
        <div class="flex-grow flex gap-2">
          <input id="searchQuery" type="text" placeholder="Cerca per Cespite, Seriale, Modello, Software, Sede o Assegnatario..." class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" onkeydown="if(event.key==='Enter')eseguiRicerca()">
          <button onclick="eseguiRicerca()" class="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg font-semibold shadow">Cerca</button>
        </div>
        <div class="flex items-center gap-2">
          <label class="text-xs font-semibold text-slate-500 whitespace-nowrap">Ordina per:</label>
          <select id="sortFilter" onchange="applicaOrdinamento()" class="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="modello_asc">Modello (A → Z)</option>
            <option value="modello_desc">Modello (Z → A)</option>
            <option value="cespite_asc">Cespite / CAPEX (Crescente)</option>
            <option value="rilevazione_desc">Ultima Rilevazione (Più recenti)</option>
          </select>
        </div>
      </div>
    </div>

    <!-- SEZIONE LICENZE NON ASSEGNATE -->
    <div class="mb-6 bg-gradient-to-r from-indigo-900 to-slate-900 text-white rounded-xl p-5 shadow-sm border border-indigo-900">
      <div class="flex justify-between items-center">
        <div class="flex items-center gap-3">
          <span class="text-2xl">📜</span>
          <div>
            <h2 class="font-bold text-sm">Licenze non assegnate</h2>
            <p class="text-xs text-indigo-200">Piattaforme, gateway e bundle software slegati da singoli apparati fisici.</p>
          </div>
        </div>
        <button onclick="togglePiattaformeGlobali()" id="btnTogglePiattaforme" class="bg-indigo-600 hover:bg-indigo-700 text-xs px-4 py-2 rounded-lg font-semibold shadow transition">📁 Visualizza Licenze non assegnate</button>
      </div>
      <div id="containerPiattaformeGlobali" class="hidden mt-4 pt-4 border-t border-indigo-800 space-y-3"></div>
    </div>

    <div id="adminActions" class="hidden mb-6 flex gap-2">
      <button onclick="apriFormNuovaLicenza()" class="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-sm font-semibold shadow">📜 Aggiungi Licenza</button>
      <button onclick="apriFormNuovo()" class="bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-lg text-sm font-semibold shadow">➕ Aggiungi Asset</button>
    </div>

    <div id="risultati" class="space-y-4"></div>

    <!-- PAGINAZIONE -->
    <div id="paginationBar" class="mt-8 flex flex-col md:flex-row justify-between items-center gap-4 bg-white px-5 py-3.5 rounded-xl border border-slate-200 shadow-sm hidden">
      <div id="paginationInfo" class="text-xs font-medium text-slate-500"></div>
      <div id="pageControls" class="flex items-center gap-1.5"></div>
      <button id="btnToggleAll" onclick="toggleMostraTutto()" class="text-xs bg-slate-900 hover:bg-black text-white px-4 py-2 rounded-lg font-semibold shadow transition">👁 Mostra tutto</button>
    </div>
  </div>

  <!-- MODAL LOGIN -->
  <div id="loginModal" class="fixed inset-0 bg-black/40 flex items-center justify-center hidden z-50">
    <div class="bg-white rounded-xl p-6 w-96 shadow-2xl border">
      <h3 class="text-lg font-bold mb-4 text-slate-900">Accesso Admin</h3>
      <div class="space-y-3">
        <input id="loginUser" type="text" placeholder="Utente" class="w-full border rounded px-3 py-1.5 text-sm">
        <input id="loginPass" type="password" placeholder="Password" class="w-full border rounded px-3 py-1.5 text-sm">
        <p id="loginError" class="text-xs text-red-500 hidden">Credenziali errate</p>
      </div>
      <div class="flex justify-end gap-2 mt-5">
        <button onclick="closeLoginModal()" class="px-3 py-1.5 text-sm text-slate-600">Annulla</button>
        <button onclick="eseguiLogin()" class="bg-blue-600 text-white px-4 py-1.5 text-sm rounded font-semibold">Accedi</button>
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
        <button id="btnEliminaModal" type="button" onclick="eliminaAssetDaForm()" class="hidden bg-rose-50 text-rose-700 text-xs px-3 py-1.5 rounded font-semibold border border-rose-200">🗑 Elimina Asset</button>
        <div class="flex gap-2">
          <button onclick="closeAssetModal()" class="px-3 py-1.5 text-sm text-slate-600">Annulla</button>
          <button onclick="salvaDatiAsset()" class="bg-blue-600 text-white px-5 py-1.5 text-sm rounded font-semibold">Salva</button>
        </div>
      </div>
    </div>
  </div>

  <!-- MODAL LICENZA -->
  <div id="licenzaModal" class="fixed inset-0 bg-black/50 flex items-center justify-center hidden z-50">
    <div class="bg-white rounded-2xl p-6 w-full max-w-lg shadow-2xl border max-h-[90vh] overflow-y-auto">
      <div class="flex justify-between items-center border-b pb-3 mb-4">
        <h3 id="licModalTitle" class="text-base font-bold text-slate-900">Gestione Licenza</h3>
        <button onclick="closeLicenzaModal()" class="text-xl font-bold">&times;</button>
      </div>
      <input type="hidden" id="licId">
      <div class="space-y-3 text-sm">
        <div><label class="text-xs font-semibold">Seriale Macchina (o GLOBALE)</label><input id="licSeriale" type="text" class="w-full border rounded px-3 py-1.5 font-mono"></div>
        <div><label class="text-xs font-semibold">Nome Software</label><input id="licNome" type="text" class="w-full border rounded px-3 py-1.5"></div>
        <div><label class="text-xs font-semibold">Tipologia</label><input id="licTipologia" type="text" class="w-full border rounded px-3 py-1.5"></div>
        <div><label class="text-xs font-semibold">Tipo Licenza</label><input id="licTipo" type="text" class="w-full border rounded px-3 py-1.5"></div>
        <div class="grid grid-cols-2 gap-2">
          <div><label class="text-xs font-semibold">Account</label><input id="licAccount" type="text" class="w-full border rounded px-3 py-1.5"></div>
          <div><label class="text-xs font-semibold">Password</label><input id="licPassword" type="text" class="w-full border rounded px-3 py-1.5"></div>
        </div>
        <div><label class="text-xs font-semibold">Note</label><textarea id="licNote" class="w-full border rounded px-3 py-1.5 text-xs h-16"></textarea></div>
        <div><label class="text-xs font-semibold">Fonte</label><input id="licFonte" type="text" class="w-full border rounded px-3 py-1.5 text-xs"></div>
      </div>
      <div class="flex justify-between items-center mt-5 border-t pt-3">
        <button id="btnEliminaLic" onclick="eliminaLicenzaDaForm()" class="hidden bg-rose-50 text-rose-700 text-xs px-3 py-1.5 rounded font-semibold border border-rose-200">🗑 Elimina Licenza</button>
        <div class="flex gap-2 ml-auto">
          <button onclick="closeLicenzaModal()" class="px-3.5 py-1.5 text-sm">Annulla</button>
          <button onclick="salvaNuovaLicenza()" class="bg-indigo-600 text-white px-5 py-1.5 text-sm rounded font-semibold">Salva Licenza</button>
        </div>
      </div>
    </div>
  </div>

  <script>
    let loggedUser = null, loggedPass = null, currentResults = [], idSelezionati = new Set(), modalitaSelezioneAttiva = false;
    let currentPage = 1, pageSize = 5, mostraTuttoAttivo = false;

    function openLoginModal() { document.getElementById("loginModal").classList.remove("hidden"); }
    function closeLoginModal() { document.getElementById("loginModal").classList.add("hidden"); }
    function closeAssetModal() { document.getElementById("assetModal").classList.add("hidden"); }
    function closeLicenzaModal() { document.getElementById("licenzaModal").classList.add("hidden"); }

    function attivaModalitaSelezione() {
      modalitaSelezioneAttiva = !modalitaSelezioneAttiva;
      const pannello = document.getElementById("pannelloSelezione");
      const btn = document.getElementById("btnAttivaSelezione");
      if (modalitaSelezioneAttiva) {
        pannello.classList.remove("hidden");
        btn.innerText = "❌ Annulla Esportazione";
        btn.className = "bg-rose-600 hover:bg-rose-700 text-white text-xs px-5 py-2.5 rounded-lg font-bold shadow-md uppercase tracking-wider";
      } else {
        pannello.classList.add("hidden");
        btn.innerText = "📊 Esporta Excel / CSV";
        btn.className = "bg-emerald-600 hover:bg-emerald-700 text-white text-xs px-5 py-2.5 rounded-lg font-bold shadow-md uppercase tracking-wider";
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

    async function togglePiattaformeGlobali() {
      const container = document.getElementById("containerPiattaformeGlobali");
      const btn = document.getElementById("btnTogglePiattaforme");
      if (container.classList.contains("hidden")) {
        try {
          const res = await fetch("/piattaforme_globali");
          const items = await res.json();
          if (items.length === 0) {
            container.innerHTML = "<p class='text-xs text-indigo-200'>Nessuna licenza non assegnata.</p>";
          } else {
            container.innerHTML = items.map(lic => `
              <div class="bg-indigo-950/80 rounded-lg p-3.5 border border-indigo-700/50 text-xs text-slate-100 flex justify-between items-center">
                <div>
                  <h4 class="font-bold text-sm text-white">${lic.nome_software}</h4>
                  <p class="text-indigo-200">Tipo: ${lic.tipo_licenza || '-'} | Account: ${lic.account || '-'} | Pwd: ${lic.password || '-'}</p>
                </div>
                ${loggedUser ? `<button onclick='apriFormModificaLicenza(${JSON.stringify(lic)})' class="bg-blue-600 hover:bg-blue-700 text-white px-2.5 py-1 rounded font-semibold">✏️ Modifica</button>` : ''}
              </div>
            `).join("");
          }
        } catch(e) { container.innerHTML = "<p class='text-xs text-red-300'>Errore caricamento.</p>"; }
        container.classList.remove("hidden");
        btn.innerText = "📁 Nascondi Licenze";
      } else {
        container.classList.add("hidden");
        btn.innerText = "📁 Visualizza Licenze non assegnate";
      }
    }

    function apriFormNuovaLicenza() {
      document.getElementById("licModalTitle").innerText = "➕ Aggiungi Licenza";
      document.getElementById("licId").value = "";
      document.getElementById("licSeriale").value = "GLOBALE";
      document.getElementById("licNome").value = "";
      document.getElementById("licTipologia").value = "";
      document.getElementById("licTipo").value = "";
      document.getElementById("licAccount").value = "";
      document.getElementById("licPassword").value = "";
      document.getElementById("licNote").value = "";
      document.getElementById("licFonte").value = "";
      document.getElementById("btnEliminaLic").classList.add("hidden");
      document.getElementById("licenzaModal").classList.remove("hidden");
    }

    function apriFormModificaLicenza(lic) {
      document.getElementById("licModalTitle").innerText = "✏ Modifica Licenza #" + lic.id;
      document.getElementById("licId").value = lic.id;
      document.getElementById("licSeriale").value = lic.seriale_macchina || "";
      document.getElementById("licNome").value = lic.nome_software || "";
      document.getElementById("licTipologia").value = lic.tipologia || "";
      document.getElementById("licTipo").value = lic.tipo_licenza || "";
      document.getElementById("licAccount").value = lic.account || "";
      document.getElementById("licPassword").value = lic.password || "";
      document.getElementById("licNote").value = lic.note || "";
      document.getElementById("licFonte").value = lic.fonte || "";
      document.getElementById("btnEliminaLic").classList.remove("hidden");
      document.getElementById("licenzaModal").classList.remove("hidden");
    }

    async function salvaNuovaLicenza() {
      const payload = {
        id: document.getElementById("licId").value ? parseInt(document.getElementById("licId").value) : null,
        seriale_macchina: document.getElementById("licSeriale").value,
        nome_software: document.getElementById("licNome").value,
        tipologia: document.getElementById("licTipologia").value,
        tipo_licenza: document.getElementById("licTipo").value,
        account: document.getElementById("licAccount").value,
        password: document.getElementById("licPassword").value,
        note: document.getElementById("licNote").value,
        fonte: document.getElementById("licFonte").value
      };
      const res = await fetch("/salva_licenza", {
        method: "POST",
        headers: { "Content-Type": "application/json", "auth-user": loggedUser, "auth-pass": loggedPass },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        closeLicenzaModal();
        eseguiRicerca();
        const container = document.getElementById("containerPiattaformeGlobali");
        if (!container.classList.contains("hidden")) { container.classList.add("hidden"); togglePiattaformeGlobali(); }
      } else { alert("Errore salvataggio licenza"); }
    }

    async function eliminaLicenzaDaForm() {
      const id = document.getElementById("licId").value;
      if (!confirm("Eliminare questa licenza?")) return;
      const res = await fetch(`/elimina_licenza/${id}`, { method: "DELETE", headers: { "auth-user": loggedUser, "auth-pass": loggedPass } });
      if (res.ok) {
        closeLicenzaModal();
        eseguiRicerca();
        const container = document.getElementById("containerPiattaformeGlobali");
        if (!container.classList.contains("hidden")) { container.classList.add("hidden"); togglePiattaformeGlobali(); }
      }
    }

    function toggleMostraTutto() {
      mostraTuttoAttivo = !mostraTuttoAttivo;
      renderizzaVista();
    }

    function vaiAPagina(num) {
      currentPage = num;
      renderizzaVista();
      window.scrollTo({ top: 0, behavior: "smooth" });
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
      currentPage = 1;
      applicaOrdinamento();
    }

    function applicaOrdinamento() {
      const criterio = document.getElementById("sortFilter").value;
      currentResults.sort((a, b) => {
        if (criterio === "modello_asc") return (a.modello || "").localeCompare(b.modello || "");
        if (criterio === "modello_desc") return (b.modello || "").localeCompare(a.modello || "");
        if (criterio === "cespite_asc") return (a.cespite || "").localeCompare(b.cespite || "", undefined, { numeric: true });
        if (criterio === "rilevazione_desc") return (b.id || 0) - (a.id || 0);
        return 0;
      });
      renderizzaVista();
    }

    function renderizzaVista() {
      const cont = document.getElementById("risultati");
      const pagBar = document.getElementById("paginationBar");
      const pagInfo = document.getElementById("paginationInfo");
      const pageControls = document.getElementById("pageControls");
      const btnToggle = document.getElementById("btnToggleAll");

      if (!currentResults.length) {
        cont.innerHTML = "<div class='p-6 bg-white rounded border text-center text-slate-500'>Nessun bene trovato.</div>";
        pagBar.classList.add("hidden");
        return;
      }

      pagBar.classList.remove("hidden");
      let elementiDaMostrare = [];
      const totale = currentResults.length;
      const totalPages = Math.ceil(totale / pageSize);

      if (mostraTuttoAttivo) {
        elementiDaMostrare = currentResults;
        pagInfo.innerHTML = `Mostrati tutti i <strong>${totale}</strong> dispositivi`;
        pageControls.innerHTML = "";
        btnToggle.innerText = "📄 Mostra a pagine (5 per scheda)";
      } else {
        if (currentPage > totalPages) currentPage = totalPages || 1;
        const startIndex = (currentPage - 1) * pageSize;
        const endIndex = Math.min(startIndex + pageSize, totale);
        elementiDaMostrare = currentResults.slice(startIndex, endIndex);

        pagInfo.innerHTML = `Visualizzati <strong>${startIndex + 1}-${endIndex}</strong> di <strong>${totale}</strong> asset`;
        btnToggle.innerText = "👁️ Mostra tutto";

        let buttonsHtml = `<button onclick="vaiAPagina(${currentPage - 1})" ${currentPage === 1 ? 'disabled class="opacity-40 cursor-not-allowed px-3 py-1.5 rounded-lg border text-xs text-slate-400"' : 'class="px-3 py-1.5 rounded-lg border hover:bg-slate-100 text-xs font-semibold text-slate-700"'}>◀ Prec</button>`;
        for (let i = 1; i <= totalPages; i++) {
          if (i === currentPage) {
            buttonsHtml += `<button class="w-8 h-8 rounded-lg bg-blue-600 text-white font-bold text-xs flex items-center justify-center">${i}</button>`;
          } else {
            buttonsHtml += `<button onclick="vaiAPagina(${i})" class="w-8 h-8 rounded-lg border bg-white hover:bg-slate-100 font-semibold text-xs text-slate-700 flex items-center justify-center">${i}</button>`;
          }
        }
        buttonsHtml += `<button onclick="vaiAPagina(${currentPage + 1})" ${currentPage === totalPages ? 'disabled class="opacity-40 cursor-not-allowed px-3 py-1.5 rounded-lg border text-xs text-slate-400"' : 'class="px-3 py-1.5 rounded-lg border hover:bg-slate-100 text-xs font-semibold text-slate-700"'}>Succ ▶</button>`;
        pageControls.innerHTML = buttonsHtml;
      }

      cont.innerHTML = elementiDaMostrare.map(item => {
        const isChecked = idSelezionati.has(item.id) ? "checked" : "";
        const checkboxHtml = modalitaSelezioneAttiva ? `<input type="checkbox" data-id="${item.id}" ${isChecked} onclick="gestisciSingolaSelezione(this)" class="item-checkbox w-5 h-5 rounded text-blue-600 cursor-pointer mr-4">` : '';
        
        let imgTag = `<div class="text-xs text-slate-400 text-center py-10 font-medium">Nessuna foto</div>`;
        if (item.foto_url && item.foto_url.trim() !== "") {
          let urlPuro = item.foto_url.trim().replace(/^\/+/, '').replace('immagini/', '');
          imgTag = `<img src="/immagini/${urlPuro}" class="h-32 w-full object-contain rounded-lg" onerror="this.style.display='none';this.nextElementSibling.style.display='block';"><div class="text-xs text-slate-400 text-center py-10 font-medium" style="display:none;">Nessuna foto</div>`;
        }

        return `
        <div class="bg-white rounded-xl shadow-sm border border-slate-200 p-5 flex flex-col md:flex-row gap-5 items-center md:items-stretch">
          <div class="flex items-center w-full">
            ${checkboxHtml}
            <div class="w-full md:w-1/4 flex items-center justify-center bg-slate-50 rounded-xl p-3 border border-slate-200 flex-shrink-0 min-h-[140px] mr-5">
              ${imgTag}
            </div>
            <div class="flex-grow">
              <div class="flex justify-between items-start">
                <div class="flex items-center gap-2">
                  <span class="text-xs uppercase bg-blue-50 text-blue-700 px-2 py-0.5 rounded font-bold">${item.ubicazione || '-'}</span>
                  ${item.ultima_rilevazione ? `<span class="text-xs bg-emerald-50 text-emerald-700 px-2 py-0.5 rounded font-medium">📅 ${item.ultima_rilevazione}</span>` : ''}
                </div>
                ${loggedUser ? `<button onclick='apriFormModifica(${JSON.stringify(item)})' class="text-xs bg-slate-100 hover:bg-slate-200 px-2.5 py-1 rounded font-semibold border">✏️ Modifica</button>` : ''}
              </div>
              <h2 class="text-lg font-bold text-slate-900 mt-1">${item.modello}</h2>
              <div class="grid grid-cols-2 md:grid-cols-3 gap-2 text-xs mt-3 text-slate-600">
                <p><strong>Cespite:</strong> ${item.cespite || '-'}</p>
                <p><strong>Seriale:</strong> <span class="font-mono font-semibold text-slate-900">${item.seriale || '-'}</span></p>
                <p><strong>Utente:</strong> ${item.utente || '-'}</p>
                <p><strong>SO:</strong> ${item.os || '-'}</p>
                <p class="col-span-2"><strong>RDA & OdA:</strong> <span class="text-blue-800 font-semibold">${item.rda || '-'}</span></p>
              </div>
              <div class="mt-3 text-xs bg-slate-50 p-2.5 rounded border">
                <strong>Specifiche:</strong> ${item.specifiche || '-'}
                ${item.password ? `<span class="ml-3 font-mono text-slate-500">| Pwd: ${item.password}</span>` : ''}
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

    async function eliminaAssetDaForm() {
      const id = document.getElementById("formId").value;
      if (!confirm("Eliminare definitivamente questo asset?")) return;
      const res = await fetch(`/elimina/${id}`, { method: "DELETE", headers: { "auth-user": loggedUser, "auth-pass": loggedPass } });
      if (res.ok) { closeAssetModal(); eseguiRicerca(); } else { alert("Errore eliminazione"); }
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
