#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ortak Yapılandırma Dosyası
==========================
Tüm modüller tarafından kullanılan sabitler, eşik değerleri ve ayarlar.
"""

import os
from pathlib import Path

# Windows terminalinde ANSI renk kodlarını etkinleştir
if os.name == 'nt':
    import ctypes
    try:
        kernel32 = ctypes.windll.kernel32
        hStdOut = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        if kernel32.GetConsoleMode(hStdOut, ctypes.byref(mode)):
            kernel32.SetConsoleMode(hStdOut, mode.value | 4)
    except Exception:
        pass


# ──────────────────────────────────────────────
# Proje Kök Dizini
# ──────────────────────────────────────────────
PROJE_DIZINI = Path(__file__).parent

# ──────────────────────────────────────────────
# Log Dosya Yolları
# ──────────────────────────────────────────────
LOG_FILE = "/var/log/auth.log"  # Gerçek Ubuntu log dosyası
TEST_LOG_FILE = str(PROJE_DIZINI / "tests" / "test_log" / "auth.log")  # Test log dosyası

# ──────────────────────────────────────────────
# Eşik Değerleri
# ──────────────────────────────────────────────
BASARISIZ_GIRIS_ESIK = 5       # Başarısız giriş denemesi eşiği
ZAMAN_PENCERESI = 300          # Zaman penceresi (saniye) - 5 dakika
KRITIK_ESIK = 10               # Kritik seviye eşiği

# ──────────────────────────────────────────────
# Tehdit Seviyeleri ve Skor Aralıkları
# ──────────────────────────────────────────────
TEHDIT_SEVIYELERI = {
    "DUSUK":   {"min": 1, "max": 3,  "renk": "\033[94m",  "emoji": "🔵"},
    "ORTA":    {"min": 4, "max": 6,  "renk": "\033[93m",  "emoji": "🟡"},
    "YUKSEK":  {"min": 7, "max": 9,  "renk": "\033[91m",  "emoji": "🔴"},
    "KRITIK":  {"min": 10, "max": 99, "renk": "\033[41m\033[97m", "emoji": "🚨"},
}

# ──────────────────────────────────────────────
# Saldırı Kalıpları (Attack Patterns)
# ──────────────────────────────────────────────
SALDIRI_KALIPLARI = [
    "Failed password",
    "Invalid user",
    "Connection closed by authenticating user",
    "Too many authentication failures",
    "refused connect",
    "Bad protocol",
]

# ──────────────────────────────────────────────
# Raporlama Ayarları
# ──────────────────────────────────────────────
RAPOR_DIZINI = str(PROJE_DIZINI / "raporlar")
JSON_RAPOR_YOLU = str(PROJE_DIZINI / "raporlar" / "olay_raporu.json")

# ──────────────────────────────────────────────
# ANSI Renk Kodları
# ──────────────────────────────────────────────
class Renkler:
    """Terminal renk kodları."""
    KIRMIZI     = "\033[91m"
    YESIL       = "\033[92m"
    SARI        = "\033[93m"
    MAVI        = "\033[94m"
    MOR         = "\033[95m"
    CYAN        = "\033[96m"
    BEYAZ       = "\033[97m"
    SIFIRLA     = "\033[0m"
    KALIN       = "\033[1m"
    YANIP_SONEN = "\033[5m"
    KIRMIZI_ARKA = "\033[41m"
    SARI_ARKA   = "\033[43m"

# Rapor dizinini oluştur
os.makedirs(RAPOR_DIZINI, exist_ok=True)
