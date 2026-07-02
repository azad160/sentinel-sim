#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Port Tarama Simülatörü (Red Team)
===================================
TCP ve SYN port tarama saldırılarını simüle eder.
"""

import sys
import os
import time
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from red_team.fake_log_generator import SahteLogUretici


# Yaygın servis portları
YAYGIN_PORTLAR = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
    443: "HTTPS", 993: "IMAPS", 995: "POP3S",
    3306: "MySQL", 5432: "PostgreSQL", 6379: "Redis",
    8080: "HTTP-Alt", 8443: "HTTPS-Alt", 27017: "MongoDB",
}


class PortTaramaSimulator:
    """
    Port tarama saldırı simülatörü.
    
    TCP tarama ve SYN tarama tekniklerini simüle ederek
    savunma sisteminin bu tür saldırıları tespit etme yeteneğini test eder.
    """

    def __init__(self, log_uretici=None, hedef_dosya=None):
        """
        Args:
            log_uretici (SahteLogUretici): Log üretici instance'ı.
            hedef_dosya (str): Hedef log dosyası.
        """
        self.log_uretici = log_uretici or SahteLogUretici(hedef_dosya or config.TEST_LOG_FILE)

    def tcp_tarama(self, ip="10.0.0.75", port_araligi=(1, 100), aralik=0.05):
        """
        Sıralı TCP port taraması simülasyonu.
        Ardışık portları tarar ve reddedilen bağlantı logları üretir.
        
        Args:
            ip (str): Saldırgan IP adresi.
            port_araligi (tuple): Taranacak port aralığı (başlangıç, bitiş).
            aralik (float): Taramalar arası bekleme.
            
        Returns:
            dict: Tarama istatistikleri.
        """
        R = config.Renkler
        baslangic_port, bitis_port = port_araligi
        port_sayisi = bitis_port - baslangic_port + 1

        self._tarama_bilgisi_yazdir("TCP SIRALI TARAMA", ip, port_sayisi)

        baslangic = time.time()

        for port in range(baslangic_port, bitis_port + 1):
            self.log_uretici.baglanti_reddedildi(ip)

            # SSH portuna denk gelirse ekstra log
            if port == 22:
                self.log_uretici.basarisiz_giris("root", ip, port)

            time.sleep(aralik)

        sure = time.time() - baslangic
        print(f"  {R.KIRMIZI}✗{R.SIFIRLA} TCP tarama tamamlandı: "
              f"{port_sayisi} port, {sure:.1f} saniye")

        return {"tip": "tcp_tarama", "ip": ip, "port_sayisi": port_sayisi, "sure": sure}

    def syn_tarama(self, ip="10.0.0.80", port_listesi=None, aralik=0.03):
        """
        SYN (yarı-açık) port taraması simülasyonu.
        Yaygın servis portlarını hedefler.
        
        Args:
            ip (str): Saldırgan IP adresi.
            port_listesi (list): Taranacak portlar (None ise yaygın portlar kullanılır).
            aralik (float): Taramalar arası bekleme.
            
        Returns:
            dict: Tarama istatistikleri.
        """
        R = config.Renkler
        portlar = port_listesi or list(YAYGIN_PORTLAR.keys())
        self._tarama_bilgisi_yazdir("SYN (YARI-AÇIK) TARAMA", ip, len(portlar))

        print(f"    {R.MOR}Hedef portlar:{R.SIFIRLA} ", end="")
        for port in portlar[:8]:
            servis = YAYGIN_PORTLAR.get(port, "?")
            print(f"{port}({servis}) ", end="")
        if len(portlar) > 8:
            print(f"... +{len(portlar) - 8} port")
        else:
            print()

        baslangic = time.time()

        for port in portlar:
            self.log_uretici.baglanti_reddedildi(ip)

            # SSH, HTTP gibi önemli portlarda ekstra denemeler
            if port == 22:
                for kullanici in ["root", "admin"]:
                    self.log_uretici.basarisiz_giris(kullanici, ip, port)

            time.sleep(aralik)

        sure = time.time() - baslangic
        print(f"  {R.KIRMIZI}✗{R.SIFIRLA} SYN tarama tamamlandı: "
              f"{len(portlar)} port, {sure:.1f} saniye")

        return {"tip": "syn_tarama", "ip": ip, "port_sayisi": len(portlar), "sure": sure}

    def hedefli_tarama(self, ip="10.0.0.90", portlar=None, aralik=0.05):
        """
        Belirli portları hedef alan tarama.
        
        Args:
            ip (str): Saldırgan IP adresi.
            portlar (list): Hedef port listesi.
            aralik (float): Taramalar arası bekleme.
            
        Returns:
            dict: Tarama istatistikleri.
        """
        R = config.Renkler
        portlar = portlar or [22, 80, 443, 3306, 5432]
        self._tarama_bilgisi_yazdir("HEDEFLİ TARAMA", ip, len(portlar))

        baslangic = time.time()

        for port in portlar:
            servis = YAYGIN_PORTLAR.get(port, "Bilinmeyen")
            self.log_uretici.baglanti_reddedildi(ip)

            if port in (22, 3306, 5432):
                # Veritabanı ve SSH portlarında ek denemeler
                self.log_uretici.basarisiz_giris("root", ip, port)
                self.log_uretici.gecersiz_kullanici("dbadmin", ip)

            time.sleep(aralik)

        sure = time.time() - baslangic
        print(f"  {R.KIRMIZI}✗{R.SIFIRLA} Hedefli tarama tamamlandı: "
              f"{len(portlar)} port, {sure:.1f} saniye")

        return {"tip": "hedefli_tarama", "ip": ip, "port_sayisi": len(portlar), "sure": sure}

    def _tarama_bilgisi_yazdir(self, tip, ip, port_sayisi):
        """Tarama başlangıç bilgisini yazdırır."""
        R = config.Renkler
        print(f"\n  {R.MOR}{R.KALIN}🔍 {tip}{R.SIFIRLA}")
        print(f"  {R.MOR}├─{R.SIFIRLA} Kaynak IP  : {ip}")
        print(f"  {R.MOR}├─{R.SIFIRLA} Port sayısı: {port_sayisi}")
        print(f"  {R.MOR}└─{R.SIFIRLA} Başlangıç  : {time.strftime('%H:%M:%S')}")


# ──────────────────────────────────────────────
# Bağımsız Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    R = config.Renkler
    print("=" * 60)
    print("  PORT TARAMA SİMÜLATÖRÜ - Bağımsız Test Modu")
    print("=" * 60)

    sim = PortTaramaSimulator()

    print(f"\n{R.SARI}SYN taraması başlatılıyor...{R.SIFIRLA}")
    sonuc = sim.syn_tarama(port_listesi=[22, 80, 443, 3306])
    print(f"  Sonuç: {sonuc}")

    print(f"\n{R.SARI}Toplam üretilen log satırı: {sim.log_uretici.uretilen_satir_sayisi}{R.SIFIRLA}")
