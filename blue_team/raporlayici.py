#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Raporlayıcı Modülü (Blue Team)
================================
Alarm üretimi, konsol çıktısı ve JSON raporlama işlevlerini sağlar.
"""

import sys
import os
import json
from datetime import datetime
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class Raporlayici:
    """
    Olay raporlama ve alarm sistemi.
    
    Tespit edilen olayları renkli konsol çıktısı olarak gösterir,
    JSON dosyasına kaydeder ve istatistiksel özet üretir.
    """

    def __init__(self, rapor_dizini=None):
        """
        Args:
            rapor_dizini (str): Raporların kaydedileceği dizin.
        """
        self.rapor_dizini = rapor_dizini or config.RAPOR_DIZINI
        os.makedirs(self.rapor_dizini, exist_ok=True)
        self.olay_listesi = []

    def olay_kaydet(self, olay, tehdit_seviyesi, tehdit_skoru):
        """
        Bir olayı kaydeder ve konsola renkli çıktı yazdırır.
        
        Args:
            olay (dict): Olay bilgileri.
            tehdit_seviyesi (str): Tehdit seviyesi.
            tehdit_skoru (int): Tehdit skoru.
        """
        R = config.Renkler

        # Olayı listeye ekle
        kayit = {
            "olay": olay,
            "tehdit_seviyesi": tehdit_seviyesi,
            "tehdit_skoru": tehdit_skoru,
            "kayit_zamani": datetime.now().isoformat(),
        }
        self.olay_listesi.append(kayit)

        # Seviyeye göre renkli çıktı
        seviye_bilgi = config.TEHDIT_SEVIYELERI.get(tehdit_seviyesi, {})
        renk = seviye_bilgi.get("renk", "")
        emoji = seviye_bilgi.get("emoji", "⚪")

        ip = olay.get("kaynak_ip", "?")
        kullanici = olay.get("kullanici_adi", "?")
        tip = olay.get("olay_tipi", "?")

        print(
            f"  {renk}{R.KALIN}[{tehdit_seviyesi:^7}]{R.SIFIRLA} "
            f"{emoji} {ip:>15} │ "
            f"Kullanıcı: {kullanici:<12} │ "
            f"{tip:<35} │ "
            f"Skor: {renk}{tehdit_skoru}{R.SIFIRLA}"
        )

    def alarm_olustur(self, olay, tehdit_seviyesi):
        """
        Kritik tehditler için görsel alarm üretir.
        
        Args:
            olay (dict): Olay bilgileri.
            tehdit_seviyesi (str): Tehdit seviyesi.
        """
        R = config.Renkler

        if tehdit_seviyesi != "KRITIK":
            return

        ip = olay.get("kaynak_ip", "?")
        skor = olay.get("tehdit_skoru", "?")

        # Terminal zili
        print("\a", end="")

        # ASCII uyarı banner'ı
        print(f"""
{R.KIRMIZI_ARKA}{R.BEYAZ}{R.KALIN}
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║   ██╗    ██╗ █████╗ ██████╗ ███╗   ██╗██╗███╗   ██╗     ║
║   ██║    ██║██╔══██╗██╔══██╗████╗  ██║██║████╗  ██║     ║
║   ██║ █╗ ██║███████║██████╔╝██╔██╗ ██║██║██╔██╗ ██║     ║
║   ██║███╗██║██╔══██║██╔══██╗██║╚██╗██║██║██║╚██╗██║     ║
║   ╚███╔███╔╝██║  ██║██║  ██║██║ ╚████║██║██║ ╚████║     ║
║    ╚══╝╚══╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝╚═╝  ╚═══╝ ║
║                                                          ║
║   🚨 KRİTİK GÜVENLİK ALARMI 🚨                         ║
║   Saldırgan IP : {ip:<39}║
║   Tehdit Skoru : {str(skor):<39}║
║   Zaman        : {datetime.now().strftime('%H:%M:%S'):<39}║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
{R.SIFIRLA}""")

    def json_rapor_kaydet(self):
        """
        Tüm olayları JSON dosyasına kaydeder.
        
        Returns:
            str: Kaydedilen dosyanın yolu.
        """
        R = config.Renkler
        zaman_etiketi = datetime.now().strftime("%Y%m%d_%H%M%S")
        dosya_adi = f"rapor_{zaman_etiketi}.json"
        dosya_yolu = os.path.join(self.rapor_dizini, dosya_adi)

        # İstatistikleri hesapla
        istatistikler = self._istatistik_hesapla()

        rapor = {
            "rapor_zamani": datetime.now().isoformat(),
            "toplam_olay": len(self.olay_listesi),
            "istatistikler": istatistikler,
            "olaylar": self.olay_listesi,
        }

        with open(dosya_yolu, "w", encoding="utf-8") as f:
            json.dump(rapor, f, ensure_ascii=False, indent=2)

        print(f"  {R.YESIL}[RAPOR]{R.SIFIRLA} JSON rapor kaydedildi: {dosya_yolu}")
        return dosya_yolu

    def ozet_yazdir(self):
        """Tüm olayların istatistiksel özetini tablo formatında yazdırır."""
        R = config.Renkler

        if not self.olay_listesi:
            print(f"\n  {R.SARI}[RAPOR]{R.SIFIRLA} Kayıtlı olay bulunmuyor.\n")
            return

        istatistik = self._istatistik_hesapla()

        print(f"""
{R.KALIN}╔══════════════════════════════════════════════════════════╗
║              📊  OLAY ÖZET RAPORU  📊                    ║
╠══════════════════════════════════════════════════════════╣{R.SIFIRLA}
  Toplam Olay Sayısı     : {R.KALIN}{istatistik['toplam_olay']}{R.SIFIRLA}
  Benzersiz IP Sayısı    : {R.KALIN}{istatistik['benzersiz_ip']}{R.SIFIRLA}
  Benzersiz Kullanıcı    : {R.KALIN}{istatistik['benzersiz_kullanici']}{R.SIFIRLA}
{R.KALIN}╠══════════════════════════════════════════════════════════╣{R.SIFIRLA}
{R.KALIN}  Tehdit Seviyesi Dağılımı:{R.SIFIRLA}""")

        for seviye, sayi in istatistik["seviye_dagilimi"].items():
            bilgi = config.TEHDIT_SEVIYELERI.get(seviye, {})
            renk = bilgi.get("renk", "")
            emoji = bilgi.get("emoji", "")
            bar = "█" * min(sayi, 40)
            print(f"    {renk}{emoji} {seviye:<8}{R.SIFIRLA} : {bar} ({sayi})")

        print(f"""
{R.KALIN}╠══════════════════════════════════════════════════════════╣{R.SIFIRLA}
{R.KALIN}  En Çok Saldıran IP'ler (Top 5):{R.SIFIRLA}""")

        for ip, sayi in istatistik["en_cok_saldiran_ipler"][:5]:
            bar = "▓" * min(sayi, 35)
            print(f"    {R.KIRMIZI}{ip:<18}{R.SIFIRLA} : {bar} ({sayi} olay)")

        print(f"""
{R.KALIN}╠══════════════════════════════════════════════════════════╣{R.SIFIRLA}
{R.KALIN}  Saldırı Tipi Dağılımı:{R.SIFIRLA}""")

        for tip, sayi in istatistik["saldiri_tipi_dagilimi"].items():
            print(f"    {R.CYAN}▸{R.SIFIRLA} {tip:<40} : {sayi}")

        print(f"{R.KALIN}╚══════════════════════════════════════════════════════════╝{R.SIFIRLA}\n")

    def sifirla(self):
        """Tüm olay kayıtlarını sıfırlar."""
        self.olay_listesi.clear()

    def _istatistik_hesapla(self):
        """Olay listesinden istatistik hesaplar."""
        if not self.olay_listesi:
            return {
                "toplam_olay": 0,
                "benzersiz_ip": 0,
                "benzersiz_kullanici": 0,
                "seviye_dagilimi": {},
                "en_cok_saldiran_ipler": [],
                "saldiri_tipi_dagilimi": {},
            }

        ipler = [k["olay"].get("kaynak_ip", "?") for k in self.olay_listesi]
        kullanicilar = [k["olay"].get("kullanici_adi", "?") for k in self.olay_listesi]
        seviyeler = [k["tehdit_seviyesi"] for k in self.olay_listesi]
        tipler = [k["olay"].get("olay_tipi", "?") for k in self.olay_listesi]

        ip_sayaci = Counter(ipler)
        seviye_sayaci = Counter(seviyeler)
        tip_sayaci = Counter(tipler)

        return {
            "toplam_olay": len(self.olay_listesi),
            "benzersiz_ip": len(set(ipler)),
            "benzersiz_kullanici": len(set(kullanicilar)),
            "seviye_dagilimi": dict(seviye_sayaci),
            "en_cok_saldiran_ipler": ip_sayaci.most_common(10),
            "saldiri_tipi_dagilimi": dict(tip_sayaci),
        }


# ──────────────────────────────────────────────
# Bağımsız Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  RAPORLAYICI - Bağımsız Test Modu")
    print("=" * 60)

    raporlayici = Raporlayici()

    # Test olayları
    test_olaylari = [
        ({"kaynak_ip": "192.168.1.100", "kullanici_adi": "root",
          "olay_tipi": "Failed password"}, "KRITIK", 15),
        ({"kaynak_ip": "192.168.1.100", "kullanici_adi": "admin",
          "olay_tipi": "Invalid user"}, "YUKSEK", 8),
        ({"kaynak_ip": "10.0.0.50", "kullanici_adi": "test",
          "olay_tipi": "Failed password"}, "ORTA", 5),
        ({"kaynak_ip": "172.16.0.1", "kullanici_adi": "ubuntu",
          "olay_tipi": "Failed password"}, "DUSUK", 2),
    ]

    print("\n--- Olay Kayıtları ---")
    for olay, seviye, skor in test_olaylari:
        raporlayici.olay_kaydet(olay, seviye, skor)

    raporlayici.alarm_olustur(test_olaylari[0][0], "KRITIK")
    raporlayici.ozet_yazdir()
    raporlayici.json_rapor_kaydet()
