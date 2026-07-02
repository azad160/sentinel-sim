#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Engelleyici Modülü (Blue Team)
===============================
Tehdit oluşturan IP adreslerini engelleme simülasyonu yapar.
UFW ve iptables komutları üretir (dry-run modunda).
"""

import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class Engelleyici:
    """
    IP engelleme yöneticisi.
    
    Varsayılan olarak dry-run modunda çalışır ve gerçek firewall
    komutlarını yalnızca ekrana yazdırır.
    """

    def __init__(self, dry_run=True):
        """
        Args:
            dry_run (bool): True ise komutlar çalıştırılmaz, sadece gösterilir.
        """
        self.dry_run = dry_run
        self.engellenen_ipler = set()
        self.eylem_gecmisi = []

    def engelle(self, ip, tehdit_seviyesi="YUKSEK"):
        """
        Bir IP adresini engeller (veya engelleme komutunu simüle eder).
        
        Args:
            ip (str): Engellenecek IP adresi.
            tehdit_seviyesi (str): Tehdit seviyesi (DUSUK/ORTA/YUKSEK/KRITIK).
            
        Returns:
            dict: Engelleme eylem bilgileri.
        """
        R = config.Renkler

        # Zaten engellenmiş mi kontrol et
        if ip in self.engellenen_ipler:
            print(f"  {R.SARI}[ENGELLEYİCİ]{R.SIFIRLA} {ip} zaten engelli, atlanıyor.")
            return None

        # Komutları oluştur
        ufw_komutu = f"sudo ufw deny from {ip} to any"
        iptables_komutu = f"sudo iptables -A INPUT -s {ip} -j DROP"

        # IP'yi engelli listesine ekle
        self.engellenen_ipler.add(ip)

        # Eylem kaydı
        eylem = {
            "ip": ip,
            "tehdit_seviyesi": tehdit_seviyesi,
            "ufw_komutu": ufw_komutu,
            "iptables_komutu": iptables_komutu,
            "zaman": datetime.now().isoformat(),
            "durum": "DRY-RUN" if self.dry_run else "UYGULANDI",
        }
        self.eylem_gecmisi.append(eylem)

        # Çıktı yazdır
        if self.dry_run:
            print(f"  {R.YESIL}[DRY-RUN]{R.SIFIRLA} {R.KALIN}IP ENGELLENDİ:{R.SIFIRLA} {ip}")
            print(f"           ├─ UFW     : {R.CYAN}{ufw_komutu}{R.SIFIRLA}")
            print(f"           └─ iptables: {R.CYAN}{iptables_komutu}{R.SIFIRLA}")
        else:
            print(f"  {R.KIRMIZI}[UYARI]{R.SIFIRLA} Gerçek mod aktif! Komut çalıştırılacak: {ufw_komutu}")
            # Gerçek modda çalıştırma (güvenlik için devre dışı)
            # os.system(ufw_komutu)

        return eylem

    def engel_kaldir(self, ip):
        """
        Bir IP adresinin engelini kaldırır.
        
        Args:
            ip (str): Engeli kaldırılacak IP adresi.
        """
        R = config.Renkler

        if ip not in self.engellenen_ipler:
            print(f"  {R.SARI}[ENGELLEYİCİ]{R.SIFIRLA} {ip} engelli listesinde değil.")
            return

        self.engellenen_ipler.discard(ip)
        ufw_komutu = f"sudo ufw delete deny from {ip} to any"

        eylem = {
            "ip": ip,
            "tehdit_seviyesi": "KALDIRILDI",
            "ufw_komutu": ufw_komutu,
            "zaman": datetime.now().isoformat(),
            "durum": "ENGEL KALDIRILDI",
        }
        self.eylem_gecmisi.append(eylem)

        print(f"  {R.YESIL}[ENGELLEYİCİ]{R.SIFIRLA} {ip} engeli kaldırıldı.")
        print(f"           └─ Komut: {R.CYAN}{ufw_komutu}{R.SIFIRLA}")

    def engellenmis_mi(self, ip):
        """IP'nin engelli olup olmadığını döndürür."""
        return ip in self.engellenen_ipler

    @property
    def engellenen_ip_sayisi(self):
        """Engellenen IP sayısı."""
        return len(self.engellenen_ipler)

    def liste_goster(self):
        """Engellenen IP'lerin listesini tablo formatında yazdırır."""
        R = config.Renkler

        if not self.engellenen_ipler:
            print(f"\n  {R.YESIL}[ENGELLEYİCİ]{R.SIFIRLA} Engellenen IP bulunmuyor.")
            return

        print(f"\n{R.KALIN}{'═' * 60}{R.SIFIRLA}")
        print(f"{R.KALIN}  🛡️  ENGELLENEN IP LİSTESİ ({len(self.engellenen_ipler)} adet){R.SIFIRLA}")
        print(f"{'═' * 60}")
        print(f"  {'IP Adresi':<20} {'Tehdit Seviyesi':<18} {'Zaman':<22}")
        print(f"  {'─' * 18}   {'─' * 16}   {'─' * 20}")

        for eylem in self.eylem_gecmisi:
            if eylem["durum"] in ("DRY-RUN", "UYGULANDI"):
                seviye = eylem["tehdit_seviyesi"]
                renk = config.TEHDIT_SEVIYELERI.get(seviye, {}).get("renk", "")
                emoji = config.TEHDIT_SEVIYELERI.get(seviye, {}).get("emoji", "")
                zaman = eylem["zaman"][11:19]  # Sadece saat kısmı
                print(f"  {eylem['ip']:<20} {renk}{emoji} {seviye:<14}{R.SIFIRLA} {zaman}")

        print(f"{'═' * 60}\n")

    def eylem_gecmisi_goster(self):
        """Tüm engelleme eylemlerinin geçmişini yazdırır."""
        R = config.Renkler

        if not self.eylem_gecmisi:
            print(f"  {R.SARI}[ENGELLEYİCİ]{R.SIFIRLA} Henüz eylem kaydı yok.")
            return

        print(f"\n{R.KALIN}  📋 Eylem Geçmişi ({len(self.eylem_gecmisi)} kayıt):{R.SIFIRLA}")
        for i, eylem in enumerate(self.eylem_gecmisi, 1):
            print(f"  {i}. [{eylem['durum']}] {eylem['ip']} - {eylem['tehdit_seviyesi']} - {eylem['zaman'][11:19]}")

    def sifirla(self):
        """Tüm engelleme kayıtlarını sıfırlar."""
        self.engellenen_ipler.clear()
        self.eylem_gecmisi.clear()


# ──────────────────────────────────────────────
# Bağımsız Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  ENGELLEYİCİ - Bağımsız Test Modu")
    print("=" * 60)

    engelleyici = Engelleyici(dry_run=True)

    # Test IP'leri engelle
    engelleyici.engelle("192.168.1.100", "KRITIK")
    engelleyici.engelle("10.0.0.50", "YUKSEK")
    engelleyici.engelle("172.16.0.5", "ORTA")
    engelleyici.engelle("192.168.1.100", "KRITIK")  # Tekrar - atlanmalı

    print(f"\nEngellenen IP sayısı: {engelleyici.engellenen_ip_sayisi}")
    engelleyici.liste_goster()

    # Engel kaldır
    engelleyici.engel_kaldir("10.0.0.50")
    engelleyici.liste_goster()
