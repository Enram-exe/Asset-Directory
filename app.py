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
    {
        "cespite": "8031000000",
        "seriale": "CZC4317KVK",
        "modello": "HP Workstation Z4 G5 (Minitower)",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM",
        "password": "Leonardo.1",
        "os": "Win 11 Pro Workstation 23H2",
        "specifiche": "Xeon w3-2423, 32GB RAM, SSD 477+477GB, RTX A4000 32GB",
        "destinazione": "Workstation Cybertech 2024",
        "rda": "RDA 3100139811",
        "foto_url": "/hp workstation z4 g5.jpg"
    },
    {
        "cespite": "8031000002",
        "seriale": "CZC4317KVJ",
        "modello": "HP Workstation Z4 G5 (Minitower)",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM1",
        "password": "Leonardo.1",
        "os": "Win 11 Pro Workstation 23H2",
        "specifiche": "Xeon w3-2423, 32GB RAM, SSD 477+477GB, RTX A4000 32GB",
        "destinazione": "Workstation Cybertech 2024",
        "rda": "RDA 3100139811",
        "foto_url": "/hp workstation z4 g5.jpg"
    },
    {
        "cespite": "8031000001",
        "seriale": "CZC4027KWK",
        "modello": "HP Workstation Z2 Desktop (Z2 mini G9)",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "Service 02",
        "password": "Leonardo.1",
        "os": "Win 11 Pro 23H2",
        "specifiche": "i7-13700, 32GB RAM, SSD 477GB, nVidia T1000 8GB",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Note Andrea",
        "foto_url": "/hp workstation z2.jpg"
    },
    {
        "cespite": "8031000031",
        "seriale": "CZC3118DC4",
        "modello": "HP Workstation Z2 Desktop (Z2 mini G9)",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM2",
        "password": "Leonardo.1",
        "os": "Windows 10",
        "specifiche": "Non specificato",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Note Andrea",
        "foto_url": "/hp workstation z2.jpg"
    },
    {
        "cespite": "8031000032",
        "seriale": "CZC4027KWJ",
        "modello": "HP Workstation Z2 Desktop (Z2 mini G9)",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "Service 01",
        "password": "Leonardo.1",
        "os": "Win 11 Pro 23H2",
        "specifiche": "i7-13700, 32GB RAM, SSD 477GB, nVidia T1000",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Note Andrea",
        "foto_url": "/hp workstation z2.jpg"
    },
    {
        "cespite": "8031000004",
        "seriale": "HYQMF64",
        "modello": "Laptop Dell Alienware M16 R2",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM3",
        "password": "Leonardo.1",
        "os": "Windows 10",
        "specifiche": "Ultra 7 155H, 32GB RAM, SSD 1TB, RTX 4070",
        "destinazione": "Sede Roma (in uso)",
        "rda": "RDA 3100158321/3100146238",
        "foto_url": "/dell alienware m16 r2.jpg"
    },
    {
        "cespite": "8031000008",
        "seriale": "FG3TSB4",
        "modello": "Dell Alienware M16 R2 (seconda unità)",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Ultra 7 155H, 16GB RAM, SSD 1TB, RTX 4070",
        "destinazione": "Sede Roma (in uso)",
        "rda": "RDA 3100158321/3100146238",
        "foto_url": "/dell alienware m16 r2.jpg"
    },
    {
        "cespite": "8031000033",
        "seriale": "S3ARAC001903P8B",
        "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM03",
        "password": "Leonardo.1",
        "os": "Win 11 Home",
        "specifiche": "i7-1360P, Check Number: XEY3",
        "destinazione": "Cybertech 2025 Roma",
        "rda": "RDA 3100158321",
        "foto_url": ""
    },
    {
        "cespite": "8031000034",
        "seriale": "S3ARAC001885RJN",
        "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM04",
        "password": "Leonardo.1",
        "os": "Win 11 Home",
        "specifiche": "i7-1360P, Check Number: F41N",
        "destinazione": "Cybertech 2025 Roma",
        "rda": "RDA 3100158321",
        "foto_url": ""
    },
    {
        "cespite": "8031000035",
        "seriale": "S3ARAC00190079F",
        "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM05",
        "password": "Leonardo.1",
        "os": "Win 11 Home",
        "specifiche": "i7-1360P, Check Number: 0CMR",
        "destinazione": "Cybertech 2025 Roma",
        "rda": "RDA 3100158321",
        "foto_url": ""
    },
    {
        "cespite": "8031000036",
        "seriale": "S3ARAC001874R6J",
        "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM06",
        "password": "Leonardo.1",
        "os": "Win 11 Home",
        "specifiche": "i7-1360P, Check Number: HARY",
        "destinazione": "Cybertech 2025 Roma",
        "rda": "RDA 3100158321",
        "foto_url": ""
    },
    {
        "cespite": "8031000037",
        "seriale": "S3ARAC001904CBX",
        "modello": "ASUS NUC 13 Pro Kit (NUC13ANH)",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "DemoRM07",
        "password": "Leonardo.1",
        "os": "Win 11 Home",
        "specifiche": "i7-1360P, Check Number: AGRK",
        "destinazione": "Cybertech 2025 Roma",
        "rda": "RDA 3100158321",
        "foto_url": ""
    },
    {
        "cespite": "8031000007",
        "seriale": "",
        "modello": "HP Z1 G9 Tower Special Projects Z1",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "Imballato",
        "password": "Imballato",
        "os": "",
        "specifiche": "Tower Special Projects",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "8031000011",
        "seriale": "",
        "modello": "HP Z1 G9 Tower Special Projects Z1",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "Imballato",
        "password": "Imballato",
        "os": "",
        "specifiche": "Tower Special Projects",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "8031000030",
        "seriale": "RZCX7016V3T",
        "modello": "Telefono Samsung Galaxy S24",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "Imballato",
        "password": "/",
        "os": "Android",
        "specifiche": "8GB RAM, 256GB Storage, Onyx Black (IMEI 1: 352809851483964, IMEI 2: 352935671483965)",
        "destinazione": "Sede Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": "/Telefono Samsung Galaxy S24.jpg"
    },
    {
        "cespite": "8031000014",
        "seriale": "G9RL61FD4P",
        "modello": "Telefono iPhone 15",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "Imballato",
        "password": "/",
        "os": "iOS",
        "specifiche": "Smartphone Apple iPhone 15",
        "destinazione": "Sede Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": "/Telefono iPhone 15.jpg"
    },
    {
        "cespite": "8031000005",
        "seriale": "",
        "modello": "Monitor HP E27m G4",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Monitor conferenza QHD USB-C 27 pollici con webcam e altoparlanti integrati",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "8031000012",
        "seriale": "",
        "modello": "Monitor HP E27m G5",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Monitor conferenza QHD USB-C 27 pollici con webcam e altoparlanti integrati",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "8031000013",
        "seriale": "",
        "modello": "Monitor HP E27m G6",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Monitor conferenza QHD USB-C 27 pollici con webcam e altoparlanti integrati",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "8031000015",
        "seriale": "2536ZBC0CRQ9",
        "modello": "Webcam USB Logitech BRIO 4K",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Ultra HD 4K, M/N: V-U0040, P/N: 960-001746",
        "destinazione": "Cybertech Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": "/Webcam USB Logitech BRIO 4K.webp"
    },
    {
        "cespite": "8031000016",
        "seriale": "2338LZ531FA9",
        "modello": "Webcam USB Logitech BRIO 4K",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Ultra HD 4K, P/N: 960-001106",
        "destinazione": "Cybertech Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": "/Webcam USB Logitech BRIO 4K.webp"
    },
    {
        "cespite": "8031000017",
        "seriale": "2536ZB60D0Y9",
        "modello": "Webcam USB Logitech BRIO 4K",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Ultra HD 4K, P/N: 960-001106",
        "destinazione": "Cybertech Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": "/Webcam USB Logitech BRIO 4K.webp"
    },
    {
        "cespite": "8031000018",
        "seriale": "",
        "modello": "Webcam USB Logitech BRIO 4K",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Ultra HD 4K, M/N: V-U0040, P/N: 960-001746",
        "destinazione": "Cybertech Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": "/Webcam USB Logitech BRIO 4K.webp"
    },
    {
        "cespite": "8031000021",
        "seriale": "00357869859",
        "modello": "Sistema Jabra PanaCast 50",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Video Bar 180° Panoramic-4K, MAC: 08C82C36E7C, P/N: 8200-231 (Black EU)",
        "destinazione": "Sale Riunioni Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000022",
        "seriale": "00357892403",
        "modello": "Sistema Jabra PanaCast 50",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Video Bar 180° Panoramic-4K, MAC: 08C82C3B922, P/N: 8200-231 (Black EU)",
        "destinazione": "Sale Riunioni Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000023",
        "seriale": "00357869727",
        "modello": "Sistema Jabra PanaCast 50",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Video Bar 180° Panoramic-4K, MAC: 08C82C36D32, P/N: 8200-231 (Black EU)",
        "destinazione": "Sale Riunioni Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000025",
        "seriale": "6115277",
        "modello": "Camera Full Frame 4K Nikon D850",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Sensore FX 45.7 MP, 4K UHD, Bluetooth/Wi-Fi",
        "destinazione": "Showroom / Eventi Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000026",
        "seriale": "2202747",
        "modello": "Obiettivo per camera 24x70 Nikon AF-S NIKKOR",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Zoom FX 24-70mm f/2.8E ED VR, Nano Crystal Coat, paraluce HB-74",
        "destinazione": "Showroom / Eventi Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000024",
        "seriale": "S01-3007509-A",
        "modello": "Speaker Portatile Wireless Sony ULT FIELD 1",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Bluetooth v5.0 (SBC/AAC), Modello SRS-ULT10/HC Nero",
        "destinazione": "Eventi / Showroom Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000029",
        "seriale": "S01-1440791-C",
        "modello": "Speaker Portatile Wireless Sony SRS-XB23",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Bluetooth v5.0 (SBC/AAC/LDAC), Modello SRS-XB23/BC Nero",
        "destinazione": "Eventi / Showroom Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000027",
        "seriale": "KN0039772",
        "modello": "Microfono Wireless RØDE Wireless GO III",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "RØDE Wireless GO III Black, sistema microfonico wireless compatto",
        "destinazione": "Showroom / Eventi Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000028",
        "seriale": "RODE Interview GO - 000000000309",
        "modello": "Rode Adattatore per interviste a mano pe",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Impugnatura per trasmettitore Wireless GO (Cod. logistico: 25930-3874)",
        "destinazione": "Showroom / Eventi Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000009",
        "seriale": "",
        "modello": "Manfrotto 190X AS kit treppiede in allum",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Kit treppiede professionale in alluminio Manfrotto 190X AS",
        "destinazione": "Showroom / Eventi Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000003",
        "seriale": "",
        "modello": "FWF-81F-2R-POE-E (Firewall Fortinet)",
        "ubicazione": "In uso",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "FortiOS",
        "specifiche": "Firewall di rete FortiWiFi con porte PoE integrate",
        "destinazione": "Infrastruttura Rete Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "8031000010",
        "seriale": "S424DFT18000560",
        "modello": "Fortinet FortiSwitch 424D-FPOE",
        "ubicazione": "In uso / Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "FortiSwitch OS",
        "specifiche": "Switch PoE a 24 Porte (M/N: FS-424D-FPOE, MAC: E8:1C:BA:5D:DA:54, P/N: P16665-01-05)",
        "destinazione": "Infrastruttura Rete Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "8031000006",
        "seriale": "",
        "modello": "Smart TV 42\" 4K Samsung",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "Tizen OS",
        "specifiche": "Display 42 pollici 4K Ultra HD",
        "destinazione": "Cybertech 2024 Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "8031000020",
        "seriale": "",
        "modello": "Monitor Touch ProLite TF5539AS-B1AG",
        "ubicazione": "Magazzino",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Display interattivo Touchscreen 55 pollici iiyama",
        "destinazione": "Showroom Roma",
        "rda": "Commessa I222500002_1 (2025)",
        "foto_url": ""
    },
    {
        "cespite": "8031000019",
        "seriale": "73309",
        "modello": "Stazione di ricarica USB, 10 Porte, 96W",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Hub caricatore USB multiplo da scrivania a 10 porte 96W",
        "destinazione": "Sede Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": "/Stazione di ricarica USB, 10 Porte, 96W.jpg"
    },
    {
        "cespite": "",
        "seriale": "",
        "modello": "Cavo adattatore da Display Port a HDMI 4",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "29/09/2026",
        "utente": "/",
        "password": "/",
        "os": "/",
        "specifiche": "Cavo adattatore convertitore video DisplayPort a HDMI 4K",
        "destinazione": "Postazioni Cybertech Roma",
        "rda": "Commessa I222400004_1 (2024)",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CN2140GF2",
        "modello": "HP Z2 Mini G5 Workstation (SC2 Client)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Workstation | P/N: 5F056EA#ABZ | Prod: HP",
        "destinazione": "Workstation compatta per SC2 Client",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "RBMRCG006602FJC",
        "modello": "ASUS Mini PC PN64-E1-B (MCX Client)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Mini PC Desktop | P/N: 90MR00W2 | Prod: ASUS",
        "destinazione": "Mini PC per MCX Client",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "BTDN838003V5",
        "modello": "Intel NUC kit (Dispatcher MCCR)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Mini PC Desktop | P/N: BLKNUC7i7DNK2E | Prod: Intel",
        "destinazione": "Mini PC Intel NUC per Dispatcher MCCR",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "98610454753",
        "modello": "Microsoft Surface Pro 4",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Tablet | P/N: SU9-00004 | Prod: Microsoft",
        "destinazione": "Tablet Microsoft Surface Pro",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "00031",
        "modello": "Tactical Table (Monitor for GenesiX Client)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Display / Tavolo Tattico | P/N: TT-39542 | Prod: ",
        "destinazione": "Tavolo interattivo touchscreen per GenesiX Client",
        "rda": "Packing List CYBER",
        "foto_url": "/Tactical Table.jpg"
    },
    {
        "cespite": "",
        "seriale": "ACCC8E7F537D",
        "modello": "AXIS Camera V5915",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Telecamera Broadcast | P/N: 0633-001-01 | Prod: AXIS",
        "destinazione": "Telecamera broadcast professionale PTZ",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "RFCT81LD6WW",
        "modello": "Samsung Galaxy S22 (for MCX on Cloud)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Smartphone | P/N: 355416331443829 | Prod: Samsung",
        "destinazione": "Smartphone LTE/5G per MCX on Cloud",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "R5CR609WBRM",
        "modello": "Samsung Galaxy S21 5G (for RIM-Use Case)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Smartphone | P/N: 352859308173627 | Prod: Samsung",
        "destinazione": "Smartphone 5G per RIM-Use Case",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "354607079892182",
        "modello": "Samsung Galaxy S10 (for RIM)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Smartphone | P/N: 806086912846 | Prod: Samsung",
        "destinazione": "Smartphone Samsung per RIM",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "760CN20G06D0008",
        "modello": "RugGear RG760 (for MCX on Cloud)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Smartphone Rugged | P/N: 860380030076298 | Prod: RugGear",
        "destinazione": "Smartphone rinforzato rugged LTE/5G",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "356332280384832",
        "modello": "CrossCall Core-Z5 (for MCX on Cloud)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Smartphone Rugged | P/N: 1001011601265 | Prod: CrossCall",
        "destinazione": "Smartphone rinforzato rugged LTE/5G",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "530322260412",
        "modello": "i.safe MOBILE 530RG (for RIM)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Smartphone Rugged / ATEX | P/N: 5303000010 | Prod: i.safe MOBILE",
        "destinazione": "Smartphone industriale certificato ATEX",
        "rda": "Packing List CYBER",
        "foto_url": "/i.safe MOBILE 530RG.jpg"
    },
    {
        "cespite": "",
        "seriale": "826TXV5130",
        "modello": "Motorola TETRA MTP6650 UHF",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Terminale Radio TETRA | P/N: MDH66PCN6TZ8AN | Prod: Motorola",
        "destinazione": "Terminale radio portatile TETRA",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "A0329",
        "modello": "Puma T3 Plus TETRA DM/410-470 (Unità 1)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Terminale Radio TETRA | P/N: 774-0730/05 | Prod: LEONARDO",
        "destinazione": "Terminale radio portatile TETRA Leonardo",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "A0330",
        "modello": "Puma T3 Plus TETRA DM/410-470 (Unità 2)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Terminale Radio TETRA | P/N: 774-0730/05 | Prod: LEONARDO",
        "destinazione": "Terminale radio portatile TETRA Leonardo",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "14O11A0641",
        "modello": "Hytera PD785G DMR VHF Radio",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Terminale Radio DMR | P/N: PD785-000G000L | Prod: Hytera",
        "destinazione": "Terminale radio portatile DMR VHF con GPS",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "B7910627",
        "modello": "KENWOOD DMR VHF Radio",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Terminale Radio DMR | P/N: NX-3200 | Prod: KENWOOD",
        "destinazione": "Terminale radio portatile DMR/NXDN",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "871TWRQ927",
        "modello": "Motorola DMR DP4801E VHF Radio",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Terminale Radio DMR | P/N: MDH56JDR9RA1AN | Prod: Motorola",
        "destinazione": "Terminale radio portatile DMR VHF",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "TWG15200036",
        "modello": "Radio TELOX",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Terminale Radio LTE | P/N: BN800 | Prod: TELOX",
        "destinazione": "Terminale radio portatile LTE Push-to-Talk (PoC)",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "A0027",
        "modello": "DTA Node 470 L/2 C",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Stazione Radio Base TETRA | P/N: 775-1366/01 | Prod: LEONARDO",
        "destinazione": "Stazione radio base TETRA Leonardo",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "143633",
        "modello": "DTA7000 V3LPW121",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Stazione Radio Base DMR | P/N: 774-1147/01 | Prod: LEONARDO",
        "destinazione": "Stazione radio base DMR Leonardo",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "4YJ106D2A102E",
        "modello": "NETGEAR Switch Series 300",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Switch di Rete | P/N: GS305P-100PES | Prod: NETGEAR",
        "destinazione": "Switch di rete Gigabit Ethernet con porte PoE",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "S01-1440788-I",
        "modello": "SONY Extra Bass Speakers (SRS-XB23)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Diffusore Audio | P/N: SRS-XB23 | Prod: SONY",
        "destinazione": "Diffusore portatile Bluetooth per Tactical Table",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "1836GG00RNG8",
        "modello": "LOGITECH Speakers Z150 (for MCX Client)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Altoparlanti Audio | P/N: 880-000626 | Prod: LOGITECH",
        "destinazione": "Altoparlanti stereo da scrivania",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "1AAN003578-1",
        "modello": "MONACOR Speakers (MKS-26/SW) (Unità 1)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Diffusori Audio | P/N: MKS-26/SW | Prod: MONACOR",
        "destinazione": "Coppia diffusori acustici da parete/scaffale",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "1AAN003578-2",
        "modello": "MONACOR Speakers (MKS-26/SW) (Unità 2)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Diffusori Audio | P/N: MKS-26/SW | Prod: MONACOR",
        "destinazione": "Coppia diffusori acustici da parete/scaffale",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "G60A0519",
        "modello": "eAm4000 (Amplificatore Audio)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Amplificatore Audio | P/N: 774-1119/01 | Prod: LEONARDO",
        "destinazione": "Unità amplificatore audio per sistemi di comunicazione",
        "rda": "Packing List CYBER",
        "foto_url": "/eAm4000 (Amplificatore Audio).jpg"
    },
    {
        "cespite": "",
        "seriale": "36120-0052930",
        "modello": "aAm4000 AC Adapter",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Adattatore di Alimentazione | P/N: TRG36A12 | Prod: ",
        "destinazione": "Alimentatore AC/DC dedicato per eAm4000",
        "rda": "Packing List CYBER",
        "foto_url": "/aAm4000 AC Adapter.jpg"
    },
    {
        "cespite": "",
        "seriale": "8030692601188",
        "modello": "EMPIRE DESK-100 Microphone",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Microfono Desktop | P/N: EMSP.DESK100 | Prod: EMPIRE",
        "destinazione": "Microfono da tavolo a collo d'oca",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "A2518",
        "modello": "Desktop Microphone eAD4000",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Microfono Desktop | P/N: HPI-2351/02 | Prod: LEONARDO",
        "destinazione": "Microfono da tavolo Leonardo per stazioni di controllo",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "121482",
        "modello": "PROMEC Power Supply 48 V",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Alimentatore DC | P/N: CSA281 | Prod: PROMEC",
        "destinazione": "Alimentatore stabilizzato AC/DC 48V",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "288000131",
        "modello": "PROMEC Power Supply 12 V",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Alimentatore DC | P/N: F-B/00771 | Prod: PROMEC",
        "destinazione": "Alimentatore stabilizzato AC/DC 12V",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "MAA1",
        "modello": "MOTOROLA Charger",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Caricabatterie Radio | P/N: WPLN4226A | Prod: Motorola",
        "destinazione": "Base di ricarica da tavolo per radio Motorola",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "14O11G0696",
        "modello": "Hytera MCU Charger",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Caricabatterie Radio | P/N: CH10A07 | Prod: Hytera",
        "destinazione": "Base di ricarica per terminali Hytera",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "1723R",
        "modello": "KENWOOD Rapid Charger",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Caricabatterie Radio | P/N: KSC-25LS | Prod: KENWOOD",
        "destinazione": "Base di ricarica rapida per radio Kenwood",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "270",
        "modello": "Dummy Load (270)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Strumento RF | P/N: 2000012 | Prod: ",
        "destinazione": "Carico fittizio RF per test trasmettitori",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "A1377",
        "modello": "Dummy Load (A1377)",
        "ubicazione": "Roma / Magazzino",
        "ultima_rilevazione": "30/09/2026",
        "utente": "",
        "password": "",
        "os": "",
        "specifiche": "Cat: Strumento RF | P/N: 776C-30 | Prod: ",
        "destinazione": "Carico fittizio RF per test trasmettitori",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CC4102W27",
        "modello": "HP Pro Mini 400 G9 (Unità 1)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 1",
        "password": "Marketing2025 (in vigore dal 28/05/2025)",
        "os": "Windows 11 Pro",
        "specifiche": "Mini PC Desktop configurato per evento ICE / Siracusa",
        "destinazione": "Postazione mobile ICE Siracusa",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CC4102W28",
        "modello": "HP Pro Mini 400 G9 (Unità 2)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 2",
        "password": "Marketing2025 (in vigore dal 28/05/2025)",
        "os": "Windows 11 Pro",
        "specifiche": "Mini PC Desktop configurato per evento ICE / Siracusa",
        "destinazione": "Postazione mobile ICE Siracusa",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "RBMRCG006527BU8",
        "modello": "ASUS Mini PC PN64-E1",
        "ubicazione": "Chieti (Showroom)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "User",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Mini PC Desktop Showroom Chieti",
        "destinazione": "Showroom Chieti",
        "rda": "Inventario Leonardo",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "S3ARAC001875R6J",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - Unità 4/5)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "User",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Core i7 13th gen, 16GB RAM",
        "destinazione": "Showroom Roma",
        "rda": "Inventario Leonardo",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "",
        "modello": "Infrastruttura / Rete Dimostrativa Leonardo",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Admin Leonardo",
        "password": "",
        "os": "Linux / Server",
        "specifiche": "Piattaforma server/gateway per comunicazioni MCX",
        "destinazione": "Showroom Roma",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "",
        "modello": "Postazioni Showroom / Mostre",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo User",
        "password": "",
        "os": "Windows",
        "specifiche": "Pacchetti software di supporto alle mostre",
        "destinazione": "Showroom / Mostre",
        "rda": "Packing List CYBER",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "",
        "modello": "Monitor HP P34hc G4 WQHD USB-C Curvo",
        "ubicazione": "Magazzino / Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "/",
        "password": "/",
        "os": "",
        "specifiche": "Display Ultrawide 34 pollici curvo WQHD (3440 x 1440), USB-C 65W, altoparlanti integrati",
        "destinazione": "Postazione Showroom / Ufficio Roma",
        "rda": "Commessa Showroom / Roma",
        "foto_url": "/hp p34hc g4.jpg"
    },
    {
        "cespite": "",
        "seriale": "",
        "modello": "Telefono VoIP Desktop IP Phone",
        "ubicazione": "Showroom / Sede Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Postazione Operatore",
        "password": "/",
        "os": "Firmware VoIP / SIP",
        "specifiche": "Telefono IP da scrivania, porta Ethernet PoE, vivavoce HD, display retroilluminato",
        "destinazione": "Comunicazioni interne / Showroom Roma",
        "rda": "Infrastruttura Telefonia / Rete",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "",
        "modello": "Cover Protettive Smartphone (iPhone 15)",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Imballato",
        "password": "/",
        "os": "/",
        "specifiche": "Custodie protettive antiurto in silicone/TPU per iPhone 15",
        "destinazione": "Dotazione smartphone aziendali Roma",
        "rda": "Accessori Telefonia",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "",
        "modello": "Cover Protettive Smartphone (Samsung Galaxy S24)",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Imballato",
        "password": "/",
        "os": "/",
        "specifiche": "Custodie protettive antiurto in silicone/TPU per Galaxy S24",
        "destinazione": "Dotazione smartphone aziendali Roma",
        "rda": "Accessori Telefonia",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "",
        "modello": "Cover Protettive Smartphone Rugged (i.safe / Crosscall / RugGear)",
        "ubicazione": "Stanzino SR",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Imballato",
        "password": "/",
        "os": "/",
        "specifiche": "Fondine e cover rinforzate da cintura per dispositivi ATEX e rugged",
        "destinazione": "Dotazione terminali mobili operativi",
        "rda": "Accessori Telefonia",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CC4102W27",
        "modello": "HP Pro Mini 400 G9 (Unità 1) (Postazione Dimostrativa)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 1 (demoelettra1234@gmail.com)",
        "password": "Marketing2025 (in vigore dal 28/05/2025; prec. DDRRoma1927)",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - Microsoft Office",
        "destinazione": "Postazione mobile configurata per evento ICE / Siracusa",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CC4102W28",
        "modello": "HP Pro Mini 400 G9 (Unità 2) (Postazione Dimostrativa)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 2 (demoelettra1234@gmail.com)",
        "password": "Marketing2025 (in vigore dal 28/05/2025; prec. DDRRoma1927)",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - Microsoft Office",
        "destinazione": "Postazione mobile configurata per evento ICE / Siracusa",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CC4102W27",
        "modello": "HP Pro Mini 400 G9 (Unità 1) (Postazione Dimostrativa)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 1",
        "password": "N/A (Servizio di sicurezza gestito)",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - Scudo Cyber",
        "destinazione": "Protezione e sicurezza per postazione dimostrativa",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CC4102W28",
        "modello": "HP Pro Mini 400 G9 (Unità 2) (Postazione Dimostrativa)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 2",
        "password": "N/A (Servizio di sicurezza gestito)",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - Scudo Cyber",
        "destinazione": "Protezione e sicurezza per postazione dimostrativa",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "CZC4027KWK",
        "modello": "HP Z2 SFF G9 Workstation (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Service 02",
        "password": "Leonardo.1",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - CyberSolution + Codex",
        "destinazione": "Postazione Cybertech 2024 (No Office, No Wi-Fi)",
        "rda": "Packing List CYBER (riga 8) / Note Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "S3ARAC001903P8B",
        "modello": "ASUS NUC 13 i7 (NUC13ANH) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM03",
        "password": "Leonardo.1",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - Cyber Solution (Client)",
        "destinazione": "Cybertech 2025 (set-ott 2025)",
        "rda": "Packing List CYBER (riga 9) / Note Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "00031",
        "modello": "Tactical Table (Tavolo Tattico Touch) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "GenesiX Client",
        "password": "N/A (Autologin / Client dedicato)",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - GenesiX Client",
        "destinazione": "Software client dimostrativo per tavolo tattico GenesiX",
        "rda": "Packing List CYBER (riga 12)",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "RBMRCG006602FJC",
        "modello": "ASUS Mini PC PN64-E1-B (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "MCX Client",
        "password": "",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - MCX Client (Mission Critical Services)",
        "destinazione": "Client per servizi voce/video mission critical on cloud",
        "rda": "Packing List CYBER (riga 6)",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "BTDN838003V5",
        "modello": "Intel NUC kit (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Dispatcher MCCR",
        "password": "",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - Dispatcher MCCR",
        "destinazione": "Postazione di dispacciamento e controllo reti radio",
        "rda": "Packing List CYBER (riga 7)",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "CZC4317KVK",
        "modello": "HP Workstation Z4 G5 minitower (1/2) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro Workstation 23H2",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Pro Workstation 23H2",
        "destinazione": "Configurato per Cybertech 2024. No Office, No Wi-Fi",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "CZC4317KVJ",
        "modello": "HP Workstation Z4 G5 minitower (2/2) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM1",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro Workstation 23H2",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Pro Workstation 23H2",
        "destinazione": "Configurato per Cybertech 2024. No Office, No Wi-Fi",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "CZC4027KWK",
        "modello": "HP Workstation Z2 Desktop (1/3) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Service 02",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro 23H2",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Pro 23H2",
        "destinazione": "Configurato per Cybertech 2024 (Service 02). No Office",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "CZC4027KWJ",
        "modello": "HP Workstation Z2 Desktop (2/3) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Service 01",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro 23H2",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Pro 23H2",
        "destinazione": "Configurato per Cybertech 2024 (Service 01). No Office",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "CZC3118DC4",
        "modello": "HP Workstation Z2 Desktop (3/3) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM2",
        "password": "Leonardo.1",
        "os": "Windows 10 Pro / Enterprise",
        "specifiche": "Configurazione Demo Showroom - Windows 10 Pro / Enterprise",
        "destinazione": "Configurato per Cybertech 2024",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CC4102W27",
        "modello": "HP Pro Mini 400 G9 (Unità 1) (Postazione Dimostrativa)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 1",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Pro",
        "destinazione": "Evento ICE e Gt Siracusa (28.05.2024)",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "8CC4102W28",
        "modello": "HP Pro Mini 400 G9 (Unità 2) (Postazione Dimostrativa)",
        "ubicazione": "Siracusa (Evento ICE)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "Demo 2",
        "password": "Leonardo.1",
        "os": "Windows 11 Pro",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Pro",
        "destinazione": "Evento ICE e Gt Siracusa (28.05.2024)",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "RBMRCG006527BU8",
        "modello": "ASUS Mini PC PN64-E1 (Postazione Dimostrativa)",
        "ubicazione": "Chieti (Showroom)",
        "ultima_rilevazione": "30/09/2026",
        "utente": "codexuser",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Home",
        "destinazione": "Show Room Chieti (configurato il 27.05.2025)",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "S3ARAC001903P8B",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 1/5) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM03",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Home",
        "destinazione": "Cybertech 2025 (driver cartella Tool su NAS)",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "S3ARAC001885RJN",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 2/5) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM04",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Home",
        "destinazione": "Cybertech 2025 (driver cartella Tool su NAS)",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "S3ARAC00190079F",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 3/5) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM05",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Home",
        "destinazione": "Cybertech 2025 (driver cartella Tool su NAS)",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "S3ARAC001875R6J",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 4/5) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM06",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Home",
        "destinazione": "Cybertech 2025 (driver cartella Tool su NAS)",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "S3ARAC001904CBX",
        "modello": "ASUS NUC 13 i7 (NUC13AHN - 5/5) (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM07",
        "password": "Leonardo.1",
        "os": "Windows 11 Home",
        "specifiche": "Configurazione Demo Showroom - Windows 11 Home",
        "destinazione": "Cybertech 2025 (driver cartella Tool su NAS)",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    },
    {
        "cespite": "",
        "seriale": "HYQMF64",
        "modello": "Notebook Dell Alienware M16 R2 (Postazione Dimostrativa)",
        "ubicazione": "Roma",
        "ultima_rilevazione": "30/09/2026",
        "utente": "DemoRM3",
        "password": "Leonardo.1",
        "os": "Windows 11",
        "specifiche": "Configurazione Demo Showroom - Windows 11",
        "destinazione": "Avviato e configurato il 15.01.2025",
        "rda": "Note Tecniche Andrea",
        "foto_url": ""
    }
]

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
        "fonte": "Packing List CYBER (riga 8) / Note Andrea"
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
        "fonte": "Packing List CYBER (riga 9) / Note Andrea"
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
        "fonte": "Packing List CYBER (riga 12)"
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
        "fonte": "Packing List CYBER (riga 6)"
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
        "fonte": "Packing List CYBER (riga 7)"
    },
    {
        "seriale_macchina": "",
        "nome_software": "SOFTWARE MC_linX",
        "tipologia": "Piattaforma / Gateway MCX",
        "tipo_licenza": "Licenza Software Leonardo MC_linX",
        "modello_macchina": "Infrastruttura / Rete Dimostrativa Leonardo",
        "locazione": "Roma",
        "account": "Admin Leonardo",
        "password": "",
        "note": "Piattaforma server/gateway per comunicazioni MCX",
        "fonte": "Packing List CYBER (riga 44)"
    },
    {
        "seriale_macchina": "",
        "nome_software": "ALTRI SOFTWARE (Bundle Demo)",
        "tipologia": "Pacchetti Software Accessori",
        "tipo_licenza": "Licenze Bundle per Scenari Dimostrativi",
        "modello_macchina": "Postazioni Showroom / Mostre",
        "locazione": "Roma",
        "account": "Demo User",
        "password": "",
        "note": "Pacchetti software di supporto alle mostre",
        "fonte": "Packing List CYBER (riga 45)"
    }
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

    # Ricarica licenze applicative non-OS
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

    # Se l'inventario ha meno dispositivi del catalogo completo, ripopola
    c.execute("SELECT COUNT(*) FROM inventario")
    count_inv = c.fetchone()[0]
    if count_inv < len(TUTTI_I_DISPOSITIVI):
        c.execute("DELETE FROM inventario")
        prog = 1
        for a in TUTTI_I_DISPOSITIVI:
            cesp = a.get("cespite", "").strip()
            if not cesp:
                cesp = f"DIR{prog:04d}"
                prog += 1
            c.execute("""
                INSERT INTO inventario (cespite, seriale, modello, ubicazione, ultima_rilevazione, utente, password, os, specifiche, destinazione, rda, foto_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                cesp, a.get("seriale", ""), a.get("modello", ""), a.get("ubicazione", ""),
                a.get("ultima_rilevazione", "29/09/2026"), a.get("utente", ""), a.get("password", ""),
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

@app.get("/foto/{nome_file}")
def servi_foto(nome_file: str):
    if os.path.exists(nome_file):
        return FileResponse(nome_file)
    p_img = os.path.join(IMG_DIR, nome_file)
    if os.path.exists(p_img):
        return FileResponse(p_img)
    raise HTTPException(status_code=404)
