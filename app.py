import os
import sqlite3
import pandas as pd
from fastapi import FastAPI, HTTPException, Header, UploadFile, File
from fastapi.responses import FileResponse, Response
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

TUTTI_I_DISPOSITIVI = [
    # --- LAURENTINA / ROMA ---
    {"cespite": "8031000000", "seriale": "CZC4317KVK", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "RDA: 3100139811 | OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    {"cespite": "8031000002", "seriale": "CZC4317KVJ", "modello": "HP Workstation Z4 G5 (Minitower)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM1", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Xeon w3-2423, 32GB RAM", "destinazione": "Workstation Cybertech", "rda": "RDA: 3100139811 | OdA: 8000278091", "foto_url": "/HP Workstation Z4 G5 (Minitower).jpg"},
    {"cespite": "8031000001", "seriale": "CZC4027KWK", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Service 02", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "i7-13700, 32GB RAM", "destinazione": "Cybertech 2024", "rda": "RDA: Note Andrea | OdA: 8000278091", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "8031000031", "seriale": "CZC3118DC4", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM2", "password": "Leonardo.1", "os": "Windows 10", "specifiche": "Non specificato", "destinazione": "Cybertech 2024", "rda": "RDA: Note Andrea | OdA: 8000278091", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "8031000032", "seriale": "CZC4027KWJ", "modello": "HP Workstation Z2 Desktop (Z2 mini G9)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Service 01", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "i7-13700, 32GB RAM", "destinazione": "Cybertech 2024", "rda": "RDA: Note Andrea | OdA: 8000278091", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "8031000004", "seriale": "HYQMF64", "modello": "Laptop Dell Alienware M16 R2", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "DemoRM3", "password": "Leonardo.1", "os": "Windows 10", "specifiche": "Ultra 7 155H, 32GB RAM", "destinazione": "Sede Roma", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/Dell Alienware M16 R2.jpg"},
    {"cespite": "8031000008", "seriale": "FG3TSB4", "modello": "Dell Alienware M16 R2 (seconda unità)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Ultra 7 155H, 16GB RAM", "destinazione": "Sede Roma", "rda": "RDA: 3100158321 | OdA: 8000278091", "foto_url": "/Dell Alienware M16 R2.jpg"},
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
    {"cespite": "DIR0040", "seriale": "8CN2140GF2", "modello": "HP Z2 Mini G5 Workstation (SC2 Client)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Workstation SC2 Client", "destinazione": "Packing List CYBER", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "DIR0041", "seriale": "RBMRCG006602FJC", "modello": "ASUS Mini PC PN64-E1-B (MCX Client)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "MCX Client", "password": "", "os": "Windows 11", "specifiche": "Mini PC ASUS PN64", "destinazione": "MCX Client", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/ASUS MINI PC PN64-bb7004MDE.jpg"},
    {"cespite": "DIR0042", "seriale": "BTDN838003V5", "modello": "Intel NUC kit (Dispatcher MCCR)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Dispatcher", "password": "", "os": "Windows 11", "specifiche": "Intel NUC Dispatcher", "destinazione": "Dispatcher MCCR", "rda": "RDA: 3100139811 | OdA: 8000297495", "foto_url": "/ASUS NUC 13 Pro Kit (NUC13ANH).jpg"},
    {"cespite": "DIR0043", "seriale": "98610454753", "modello": "Microsoft Surface Pro 4", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Tablet Microsoft", "destinazione": "Packing List CYBER", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 4.png"},
    {"cespite": "DIR0044", "seriale": "00031", "modello": "Tactical Table (Monitor for GenesiX Client)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "GenesiX", "password": "", "os": "Win 11", "specifiche": "Tavolo interattivo touchscreen", "destinazione": "GenesiX Client", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Tactical Table.jpg"},
    {"cespite": "DIR0045", "seriale": "ACCC8E7F537D", "modello": "AXIS Camera V5915", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Telecamera Broadcast PTZ", "destinazione": "Packing List CYBER", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/AXIS Camera V5915.jpg"},
    {"cespite": "DIR0046", "seriale": "RFCT81LD6WW", "modello": "Samsung Galaxy S22 (for MCX on Cloud)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone LTE/5G", "destinazione": "MCX Cloud", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Samsung Galaxy S22"},
    {"cespite": "DIR0047", "seriale": "R5CR609WBRM", "modello": "Samsung Galaxy S21 5G (for RIM-Use Case)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone 5G", "destinazione": "RIM-Use Case", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Samsung Galaxy S21.jpg"},
    {"cespite": "DIR0048", "seriale": "354607079892182", "modello": "Samsung Galaxy S10 (for RIM)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone Samsung", "destinazione": "RIM", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Samsung Galaxy S10.jpg"},
    {"cespite": "DIR0049", "seriale": "760CN20G06D0008", "modello": "RugGear RG760 (for MCX on Cloud)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone Rugged", "destinazione": "MCX Cloud", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/RugGear RG760.jpg"},
    {"cespite": "DIR0050", "seriale": "356332280384832", "modello": "CrossCall Core-Z5 (for MCX on Cloud)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone Rugged 5G", "destinazione": "MCX Cloud", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/CrossCall Core-Z5.jpg"},
    {"cespite": "DIR0051", "seriale": "530322260412", "modello": "i.safe MOBILE 530RG (for RIM)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "Android", "specifiche": "Smartphone ATEX", "destinazione": "RIM", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/i.safe MOBILE 530RG.jpg"},
    {"cespite": "DIR0052", "seriale": "826TXV5130", "modello": "Motorola TETRA MTP6650 UHF", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Terminale TETRA", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Motorola TETRA MTP6650 UHF.jpg"},
    {"cespite": "DIR0053", "seriale": "A0329", "modello": "Puma T3 Plus TETRA DM/410-470 (Unità 1)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Terminale TETRA Leonardo", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Puma T3 Plus TETRA DM410-470.jpg"},
    {"cespite": "DIR0054", "seriale": "A0330", "modello": "Puma T3 Plus TETRA DM/410-470 (Unità 2)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Terminale TETRA Leonardo", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Puma T3 Plus TETRA DM410-470.jpg"},
    {"cespite": "DIR0055", "seriale": "14O11A0641", "modello": "Hytera PD785G DMR VHF Radio", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Radio DMR VHF", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Hytera PD785G DMR VHF Radio.jpg"},
    {"cespite": "DIR0056", "seriale": "B7910627", "modello": "KENWOOD DMR VHF Radio", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Radio DMR VHF", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/KENWOOD DMR VHF Radio.png"},
    {"cespite": "DIR0057", "seriale": "871TWRQ927", "modello": "Motorola DMR DP4801E VHF Radio", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Radio DMR VHF", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Motorola DMR DP4801E VHF Radio.jpg"},
    {"cespite": "DIR0058", "seriale": "TWG15200036", "modello": "Radio TELOX", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Radio PoC LTE", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Radio TELOX.jpg"},
    {"cespite": "DIR0059", "seriale": "A0027", "modello": "DTA Node 470 L/2 C", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Stazione Base TETRA", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/DTA Node 470 L2 C.jpg"},
    {"cespite": "DIR0060", "seriale": "143633", "modello": "DTA7000 V3LPW121", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Stazione Base DMR", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/DTA7000 V3LPW121.jpg"},
    {"cespite": "DIR0061", "seriale": "4YJ106D2A102E", "modello": "NETGEAR Switch Series 300", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Switch PoE", "destinazione": "Rete", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/NETGEAR Switch Series 300.jpg"},
    {"cespite": "DIR0062", "seriale": "S01-1440788-I", "modello": "SONY Extra Bass Speakers (SRS-XB23)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Diffusore Bluetooth", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Speaker Portatile Wireless Sony SRS-XB23.jpg"},
    {"cespite": "DIR0063", "seriale": "1836GG00RNG8", "modello": "LOGITECH Speakers Z150 (for MCX Client)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Altoparlanti stereo", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/LOGITECH Speakers Z150.jpg"},
    {"cespite": "DIR0064", "seriale": "1AAN003578-1", "modello": "MONACOR Speakers (MKS-26/SW) (Unità 1)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Diffusori da parete", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/MONACOR Speakers (MKS-26SW).jpg"},
    {"cespite": "DIR0065", "seriale": "1AAN003578-2", "modello": "MONACOR Speakers (MKS-26/SW) (Unità 2)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Diffusori da parete", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/MONACOR Speakers (MKS-26SW).jpg"},
    {"cespite": "DIR0066", "seriale": "G60A0519", "modello": "eAm4000 (Amplificatore Audio)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Amplificatore Audio", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/eAm4000 (Amplificatore Audio).jpg"},
    {"cespite": "DIR0067", "seriale": "36120-0052930", "modello": "aAm4000 AC Adapter", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Alimentatore AC/DC", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/aAm4000 AC Adapter.jpg"},
    {"cespite": "DIR0068", "seriale": "8030692601188", "modello": "EMPIRE DESK-100 Microphone", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Microfono da tavolo", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Desktop Microphone eAD4000.jpg"},
    {"cespite": "DIR0069", "seriale": "A2518", "modello": "Desktop Microphone eAD4000", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Microfono Leonardo", "destinazione": "Audio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Desktop Microphone eAD4000.jpg"},
    {"cespite": "DIR0070", "seriale": "121482", "modello": "PROMEC Power Supply 48 V", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Alimentatore DC 48V", "destinazione": "Power", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/PROMEC Power Supply 12 V.jpg"},
    {"cespite": "DIR0071", "seriale": "288000131", "modello": "PROMEC Power Supply 12 V", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Alimentatore DC 12V", "destinazione": "Power", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/PROMEC Power Supply 12 V.jpg"},
    {"cespite": "DIR0072", "seriale": "MAA1", "modello": "MOTOROLA Charger", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Caricabatterie Motorola", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/MOTOROLA Charger.jpg"},
    {"cespite": "DIR0073", "seriale": "14O11G0696", "modello": "Hytera MCU Charger", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Caricabatterie Hytera", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Hytera MCU Charger.jpg"},
    {"cespite": "DIR0074", "seriale": "1723R", "modello": "KENWOOD Rapid Charger", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Caricatore Kenwood", "destinazione": "Radio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/KENWOOD Rapid Charger.jpeg"},
    {"cespite": "DIR0075", "seriale": "270", "modello": "Dummy Load (270)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Carico fittizio RF", "destinazione": "RF", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Dummy Load.jpg"},
    {"cespite": "DIR0076", "seriale": "A1377", "modello": "Dummy Load (A1377)", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "", "password": "", "os": "", "specifiche": "Carico fittizio RF", "destinazione": "RF", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Dummy Load.jpg"},
    {"cespite": "DIR0077", "seriale": "ACT1250-ALW", "modello": "Alienware Aurora ACT1250", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Magazzino", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Desktop Gaming", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Alienware Aurora ACT1250.jpg"},
    {"cespite": "DIR0078", "seriale": "244G9V1A3470", "modello": "Grandstream GXV-3470", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "VoIP", "password": "/", "os": "Android", "specifiche": "IP Video Phone 7", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Grandstream GXV-3470.jpg"},
    {"cespite": "DIR0079", "seriale": "R5CT9056XCV", "modello": "Galaxy XCover6 Pro Ent. Edition", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Imballato", "password": "/", "os": "Android", "specifiche": "Rugged 5G", "destinazione": "Mobile", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Galaxy XCover6 Pro Ent. Edition.jpg"},
    {"cespite": "DIR0080", "seriale": "3CQ1420P34", "modello": "hp p34hc g4", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Display Ultrawide 34", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/hp p34hc g4.jpg"},
    {"cespite": "DIR0081", "seriale": "CZC3411SFF", "modello": "HP Pro SFF 400 G9", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Desktop SFF", "destinazione": "Ufficio", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/HP Pro SFF 400 G9.jpg"},
    {"cespite": "DIR0082", "seriale": "CZC2489IDS", "modello": "HP Z2 Mini G9 P IDS", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Mini Workstation", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/HP Z2 Mini G9 P IDS.jpg"},
    {"cespite": "DIR0083", "seriale": "RBMRCG006602FJC", "modello": "ASUS MINI PC PN64-bb7004MDE", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "MCX", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Mini PC PN64", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/ASUS MINI PC PN64-bb7004MDE.jpg"},
    {"cespite": "DIR0084", "seriale": "S3ARAC001875R6J", "modello": "Asus Nuc 13 i7-1360P", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "NUC Kit i7", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Asus Nuc 13 I7-1360P.jpg"},
    {"cespite": "DIR0085", "seriale": "KVM4K-8P-2024", "modello": "KVM-Switch", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "KVM HDMI/USB", "destinazione": "Regia", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/KVM-Switch.jpg"},
    {"cespite": "DIR0086", "seriale": "012398457153", "modello": "Microsoft Surface Pro 10 for Business", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Demo", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Tablet Touch", "destinazione": "Showroom", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Microsoft Surface Pro 10 for Business.jpg"},
    {"cespite": "DIR0087", "seriale": "10000000d8b4e7a1", "modello": "Raspberry Pi 5 8GB single-board computer", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Admin", "password": "/", "os": "Linux", "specifiche": "SBC Pi 5", "destinazione": "Lab", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Raspberry Pi 5 8GB single-board computer.jpg"},
    {"cespite": "DIR0088", "seriale": "R5AW70BUDS3", "modello": "Samsung Galaxy Buds3", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "Imballato", "password": "/", "os": "/", "specifiche": "Auricolari ANC", "destinazione": "Accessori", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Samsung Galaxy Buds3.jpg"},
    {"cespite": "DIR0089", "seriale": "TH-A4-98412", "modello": "Stampante termica A4", "ubicazione": "Laurentina", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Stampante termica", "destinazione": "Mobile", "rda": "RDA: 3100146238 | OdA: 8000308445", "foto_url": "/Stampante termica A4.jpg"},
    {"cespite": "DIR0090", "seriale": "8CC4102W27", "modello": "HP Pro Mini 400 G9 (Unità 1)", "ubicazione": "Siracusa", "ultima_rilevazione": "01/10/2026", "utente": "Demo 1", "password": "Marketing2025", "os": "Win 11", "specifiche": "Mini PC ICE", "destinazione": "Siracusa", "rda": "RDA: Note Andrea | OdA: 8000308445", "foto_url": "/HP Pro Mini 400 G9 mini desktop.jpg"},
    {"cespite": "DIR0091", "seriale": "8CC4102W28", "modello": "HP Pro Mini 400 G9 (Unità 2)", "ubicazione": "Siracusa", "ultima_rilevazione": "01/10/2026", "utente": "Demo 2", "password": "Marketing2025", "os": "Win 11", "specifiche": "Mini PC ICE", "destinazione": "Siracusa", "rda": "RDA: Note Andrea | OdA: 8000308445", "foto_url": "/HP Pro Mini 400 G9 mini desktop.jpg"},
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
    {"cespite": "CONSUMO-455", "seriale": "N/A-455", "modello": "Adattatore Wifi Hmlet (Unità 1)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Materiale consumo", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": ""},
    {"cespite": "CONSUMO-456", "seriale": "N/A-456", "modello": "Adattatore Wifi Hmlet (Unità 2)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Materiale consumo", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": ""},
    {"cespite": "CONSUMO-462", "seriale": "N/A-462", "modello": "SSD M2 Portable Kingstone (Unità 1)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Storage portatile", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": ""},
    {"cespite": "CONSUMO-463", "seriale": "N/A-463", "modello": "SSD M2 Portable Kingstone (Unità 2)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Storage portatile", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": ""},
    {"cespite": "CONSUMO-467", "seriale": "N/A-467", "modello": "Hub multiplo USB (Unità 1)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Hub USB consumo", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": "/Stazione di ricarica USB, 10 Porte, 96W.jpg"},
    {"cespite": "CONSUMO-468", "seriale": "N/A-468", "modello": "Hub multiplo USB (Unità 2)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Hub USB consumo", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000309116", "foto_url": "/Stazione di ricarica USB, 10 Porte, 96W.jpg"},
    {"cespite": "CAPEX-478", "seriale": "N/A-478", "modello": "HP Z2 Mini G9 P IDS", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "Leonardo.1", "os": "Win 11 Pro", "specifiche": "Mini Workstation", "destinazione": "Showroom Firenze", "rda": "RDA: 3100146238 | OdA: 8000308171", "foto_url": "/HP Workstation Z2 Desktop (Z2 mini G9).jpg"},
    {"cespite": "CAPEX-481", "seriale": "S01-30070508-9", "modello": "Cassa Bluetooth Sony", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Cassa audio portatile", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Speaker Portatile Wireless Sony SRS-XB23.jpg"},
    {"cespite": "CAPEX-482", "seriale": "RFAY61EJ7DE", "modello": "Samsung Galaxy Buds3 (Unità 1)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Auricolari wireless", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Samsung Galaxy Buds3.jpg"},
    {"cespite": "CAPEX-483", "seriale": "RF2Y60KWA3W", "modello": "Samsung Galaxy Buds3 (Unità 2)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Auricolari wireless", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Samsung Galaxy Buds3.jpg"},
    {"cespite": "CAPEX-484", "seriale": "RFAY61EJ6CP", "modello": "Samsung Galaxy Buds3 (Unità 3)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Auricolari wireless", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Samsung Galaxy Buds3.jpg"},
    {"cespite": "CAPEX-486", "seriale": "352681306874927", "modello": "Galaxy XCover6 Pro Ent. Edition (U. 1)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Android", "specifiche": "Smartphone rugged", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000335764", "foto_url": "/Galaxy XCover6 Pro Ent. Edition.jpg"},
    {"cespite": "CAPEX-487", "seriale": "352681306881682", "modello": "Galaxy XCover6 Pro Ent. Edition (U. 2)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Android", "specifiche": "Smartphone rugged", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000335764", "foto_url": "/Galaxy XCover6 Pro Ent. Edition.jpg"},
    {"cespite": "CAPEX-488", "seriale": "352681306897043", "modello": "Galaxy XCover6 Pro Ent. Edition (U. 3)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Android", "specifiche": "Smartphone rugged", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000335764", "foto_url": "/Galaxy XCover6 Pro Ent. Edition.jpg"},
    {"cespite": "CONSUMO-492", "seriale": "N/A-492", "modello": "Asus Nuc 13 I7-1360P", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "Leonardo.1", "os": "Win 11", "specifiche": "Mini PC Asus Nuc", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000335764", "foto_url": "/Asus Nuc 13 I7-1360P.jpg"},
    {"cespite": "CONSUMO-497", "seriale": "N/A-497", "modello": "STAMPANTE PORTATILE TERMICA A4", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "Stampante termica portatile", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000335764", "foto_url": "/Stampante termica A4.jpg"},
    {"cespite": "CONSUMO-533", "seriale": "N/A-533", "modello": "KVM-Switch", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "/", "specifiche": "KVM Switch", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/KVM-Switch.jpg"},
    {"cespite": "CONSUMO-537", "seriale": "N/A-537", "modello": "Raspberry Pi 5 8GB (Unità 1)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Linux", "specifiche": "SBC Raspberry Pi 5", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Raspberry Pi 5 8GB single-board computer.jpg"},
    {"cespite": "CONSUMO-538", "seriale": "N/A-538", "modello": "Raspberry Pi 5 8GB (Unità 2)", "ubicazione": "Firenze", "ultima_rilevazione": "01/10/2026", "utente": "/", "password": "/", "os": "Linux", "specifiche": "SBC Raspberry Pi 5", "destinazione": "Showroom Firenze", "rda": "RDA: 3100158321 | OdA: 8000337070", "foto_url": "/Raspberry Pi 5 8GB single-board computer.jpg"}
]

LICENZE_APPLICATIVE = [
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

class ExportIdsModel(BaseModel):
    ids: List[int]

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

    lista_dati = []
    for r in rows:
        lista_dati.append({
            "ID": r["id"],
            "Cespite / CAPEX": r["cespite"],
            "Seriale (S/N)": r["seriale"],
            "Modello / Descrizione": r["modello"],
            "Ubicazione": r["ubicazione"],
            "Ultima Rilevazione": r["ultima_rilevazione"],
            "Utente": r["utente"],
            "Password Locale": r["password"],
            "Sistema Operativo": r["os"],
            "RDA & OdA": r["rda"],
            "Specifiche Hardware": r["specifiche"],
            "Destinazione d'Uso": r["destinazione"]
        })

    df = pd.DataFrame(lista_dati)
    csv_data = df.to_csv(index=False, sep=';', encoding='utf-8-sig')
    return Response(content=csv_data, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=inventario_selezionato.csv"})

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
