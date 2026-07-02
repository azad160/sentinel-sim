#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sahte Log Üretici (Red Team)
==============================
Gerçekçi auth.log satırları üreterek güvenlik sistemini test eder.
"""

import sys
import os
import random
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class SahteLogUretici:
    """
    Gerçekçi auth.log girdileri üreten sınıf.
    
    SSH giriş denemeleri, geçersiz kullanıcı girişleri ve
    bağlantı hataları gibi log satırları üretir.
    """

    def __init__(self, hedef_dosya=None, sunucu_adi="ubuntu-server"):
        """
        Args:
            hedef_dosya (str): Logların yazılacağı dosya yolu.
            sunucu_adi (str): Log satırlarında kullanılacak sunucu adı.
        """
        self.hedef_dosya = hedef_dosya or config.TEST_LOG_FILE
        self.sunucu_adi = sunucu_adi
        self.uretilen_satir_sayisi = 0
        self.uretilen_saldiri_sayisi = 0

        # Hedef dizini oluştur
        os.makedirs(os.path.dirname(self.hedef_dosya), exist_ok=True)

    def basarisiz_giris(self, kullanici="root", ip="192.168.1.100", port=22):
        """Başarısız SSH giriş denemesi log satırı üretir."""
        mesaj = f"Failed password for {kullanici} from {ip} port {port} ssh2"
        self.uretilen_saldiri_sayisi += 1
        self._satir_yaz(self._log_satiri_olustur(mesaj))

    def gecersiz_kullanici(self, kullanici="hacker", ip="10.0.0.1"):
        """Geçersiz kullanıcı ile giriş denemesi log satırı üretir."""
        mesaj = f"Invalid user {kullanici} from {ip} port 22"
        self.uretilen_saldiri_sayisi += 1
        self._satir_yaz(self._log_satiri_olustur(mesaj))

    def baglanti_kapatildi(self, kullanici="admin", ip="172.16.0.5"):
        """Kimlik doğrulama sırasında kapatılan bağlantı log satırı üretir."""
        mesaj = f"Connection closed by authenticating user {kullanici} {ip} port 22 [preauth]"
        self.uretilen_saldiri_sayisi += 1
        self._satir_yaz(self._log_satiri_olustur(mesaj))

    def cok_fazla_deneme(self, ip="192.168.1.100"):
        """Çok fazla kimlik doğrulama hatası log satırı üretir."""
        mesaj = f"Too many authentication failures for root from {ip} port 22 ssh2"
        self.uretilen_saldiri_sayisi += 1
        self._satir_yaz(self._log_satiri_olustur(mesaj))

    def basarili_giris(self, kullanici="admin", ip="192.168.1.1"):
        """Başarılı SSH girişi log satırı üretir (false-positive testi için)."""
        mesaj = f"Accepted password for {kullanici} from {ip} port 22 ssh2"
        self._satir_yaz(self._log_satiri_olustur(mesaj))

    def baglanti_reddedildi(self, ip="10.0.0.99"):
        """Reddedilen bağlantı log satırı üretir."""
        mesaj = f"refused connect from {ip} ({ip})"
        self.uretilen_saldiri_sayisi += 1
        self._satir_yaz(self._log_satiri_olustur(mesaj))

    def _zaman_damgasi(self):
        """Gerçekçi syslog formatında zaman damgası üretir."""
        simdi = datetime.now()
        # Syslog formatı: "Jul  3 00:15:23"
        ay_isimleri = {
            1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
            5: "May", 6: "Jun", 7: "Jul", 8: "Aug",
            9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
        }
        ay = ay_isimleri[simdi.month]
        gun = f"{simdi.day:>2}"
        saat = simdi.strftime("%H:%M:%S")
        return f"{ay} {gun} {saat}"

    def _rastgele_pid(self):
        """Rastgele bir PID numarası üretir."""
        return random.randint(1000, 65535)

    def _log_satiri_olustur(self, mesaj):
        """
        Tam formatlı bir syslog satırı oluşturur.
        Format: "Jul  3 00:15:23 ubuntu-server sshd[12345]: mesaj"
        """
        return f"{self._zaman_damgasi()} {self.sunucu_adi} sshd[{self._rastgele_pid()}]: {mesaj}"

    def _satir_yaz(self, satir):
        """Log satırını hedef dosyaya yazar."""
        with open(self.hedef_dosya, "a", encoding="utf-8") as f:
            f.write(satir + "\n")
        self.uretilen_satir_sayisi += 1


# ──────────────────────────────────────────────
# Bağımsız Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    R = config.Renkler
    print("=" * 60)
    print("  SAHTE LOG ÜRETİCİ - Bağımsız Test Modu")
    print("=" * 60)

    uretici = SahteLogUretici()

    # Test logları üret
    uretici.basarisiz_giris("root", "192.168.1.100")
    uretici.gecersiz_kullanici("hacker", "10.0.0.50")
    uretici.baglanti_kapatildi("admin", "172.16.0.5")
    uretici.cok_fazla_deneme("192.168.1.100")
    uretici.basarili_giris("admin", "192.168.1.1")
    uretici.baglanti_reddedildi("10.0.0.99")

    print(f"\n  {R.YESIL}✓{R.SIFIRLA} {uretici.uretilen_satir_sayisi} satır üretildi → {uretici.hedef_dosya}")

    # Üretilen dosyayı göster
    print(f"\n  --- Üretilen Log Dosyası ---")
    with open(uretici.hedef_dosya, "r") as f:
        for satir in f:
            print(f"  {satir.strip()}")
