#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SSH Brute Force Simülatörü (Red Team)
=======================================
Farklı SSH brute-force saldırı tekniklerini simüle eder.
"""

import sys
import os
import time
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from red_team.fake_log_generator import SahteLogUretici


# Yaygın kullanıcı adları
KULLANICI_LISTESI = [
    "root", "admin", "ubuntu", "test", "user", "guest",
    "postgres", "mysql", "www-data", "ftpuser", "oracle",
    "pi", "vagrant", "deploy", "git", "jenkins", "nagios",
    "tomcat", "redis", "elasticsearch",
]

# Yaygın parolalar (simülasyon amaçlı)
PAROLA_LISTESI = [
    "123456", "password", "admin", "root", "toor",
    "letmein", "qwerty", "abc123", "monkey", "master",
    "dragon", "login", "princess", "solo", "passw0rd",
]


class SSHBruteForceSimulator:
    """
    SSH brute-force saldırı simülatörü.
    
    Hızlı, yavaş, dağıtık ve sözlük tabanlı saldırıları simüle eder.
    """

    def __init__(self, log_uretici=None, hedef_dosya=None):
        """
        Args:
            log_uretici (SahteLogUretici): Log üretici instance'ı.
            hedef_dosya (str): Hedef log dosyası (log_uretici yoksa kullanılır).
        """
        self.log_uretici = log_uretici or SahteLogUretici(hedef_dosya or config.TEST_LOG_FILE)

    def hizli_saldiri(self, ip="10.0.0.50", deneme_sayisi=50, aralik=0.05):
        """
        Hızlı brute-force saldırısı.
        Tek IP'den çok sayıda hızlı deneme yapar.
        
        Args:
            ip (str): Saldırgan IP adresi.
            deneme_sayisi (int): Toplam deneme sayısı.
            aralik (float): Denemeler arası bekleme süresi (saniye).
            
        Returns:
            dict: Saldırı istatistikleri.
        """
        R = config.Renkler
        self._saldiri_bilgisi_yazdir("HIZLI BRUTE FORCE", ip, deneme_sayisi)

        baslangic = time.time()

        for i in range(deneme_sayisi):
            kullanici = random.choice(KULLANICI_LISTESI)

            # Farklı saldırı kalıplarını karıştır
            secim = random.random()
            if secim < 0.65:
                self.log_uretici.basarisiz_giris(kullanici, ip)
            elif secim < 0.85:
                self.log_uretici.gecersiz_kullanici(kullanici, ip)
            elif secim < 0.95:
                self.log_uretici.baglanti_kapatildi(kullanici, ip)
            else:
                self.log_uretici.cok_fazla_deneme(ip)

            time.sleep(aralik)

        sure = time.time() - baslangic
        print(f"  {R.KIRMIZI}✗{R.SIFIRLA} Saldırı tamamlandı: {deneme_sayisi} deneme, {sure:.1f} saniye")

        return {"tip": "hizli", "ip": ip, "deneme": deneme_sayisi, "sure": sure}

    def yavas_saldiri(self, ip="10.0.0.100", deneme_sayisi=20, aralik=2.0):
        """
        Yavaş ve gizli brute-force saldırısı.
        IDS/IPS sistemlerini atlatmak için uzun aralıklarla deneme yapar.
        
        Args:
            ip (str): Saldırgan IP adresi.
            deneme_sayisi (int): Toplam deneme sayısı.
            aralik (float): Denemeler arası bekleme süresi (saniye).
            
        Returns:
            dict: Saldırı istatistikleri.
        """
        R = config.Renkler
        self._saldiri_bilgisi_yazdir("YAVAŞ / GİZLİ SALDIRI", ip, deneme_sayisi)

        baslangic = time.time()

        for i in range(deneme_sayisi):
            kullanici = KULLANICI_LISTESI[i % len(KULLANICI_LISTESI)]

            # Yavaş saldırılarda daha az çeşitlilik (tespit edilmemek için)
            if random.random() < 0.8:
                self.log_uretici.basarisiz_giris(kullanici, ip)
            else:
                self.log_uretici.gecersiz_kullanici(kullanici, ip)

            # Rastgele gecikme ekle (daha gerçekçi)
            gecikme = aralik + random.uniform(-0.5, 0.5)
            time.sleep(max(0.1, gecikme))

            if (i + 1) % 5 == 0:
                print(f"    {R.SARI}...{R.SIFIRLA} {i + 1}/{deneme_sayisi} deneme gönderildi")

        sure = time.time() - baslangic
        print(f"  {R.KIRMIZI}✗{R.SIFIRLA} Gizli saldırı tamamlandı: {deneme_sayisi} deneme, {sure:.1f} saniye")

        return {"tip": "yavas", "ip": ip, "deneme": deneme_sayisi, "sure": sure}

    def dagitik_saldiri(self, ip_sayisi=10, ip_basina_deneme=5, aralik=0.1):
        """
        Dağıtık brute-force saldırısı (botnet simülasyonu).
        Birden fazla IP'den eşzamanlı saldırı simüle eder.
        
        Args:
            ip_sayisi (int): Saldırıda kullanılacak farklı IP sayısı.
            ip_basina_deneme (int): Her IP'nin yapacağı deneme sayısı.
            aralik (float): Denemeler arası bekleme.
            
        Returns:
            dict: Saldırı istatistikleri.
        """
        R = config.Renkler
        toplam = ip_sayisi * ip_basina_deneme
        self._saldiri_bilgisi_yazdir("DAĞITIK SALDIRI (BOTNET)", f"{ip_sayisi} IP", toplam)

        # Rastgele IP'ler üret
        ip_listesi = [self._rastgele_ip() for _ in range(ip_sayisi)]
        print(f"    {R.MOR}Botnet IP'leri:{R.SIFIRLA} {', '.join(ip_listesi[:5])}...")

        baslangic = time.time()

        for tur in range(ip_basina_deneme):
            for ip in ip_listesi:
                kullanici = random.choice(KULLANICI_LISTESI)
                self.log_uretici.basarisiz_giris(kullanici, ip)
                time.sleep(aralik)

            print(f"    {R.SARI}...{R.SIFIRLA} Tur {tur + 1}/{ip_basina_deneme} tamamlandı")

        sure = time.time() - baslangic
        print(f"  {R.KIRMIZI}✗{R.SIFIRLA} Dağıtık saldırı tamamlandı: "
              f"{ip_sayisi} IP × {ip_basina_deneme} deneme = {toplam} toplam, {sure:.1f} saniye")

        return {
            "tip": "dagitik", "ip_sayisi": ip_sayisi,
            "ip_basina_deneme": ip_basina_deneme,
            "toplam_deneme": toplam, "sure": sure,
            "ip_listesi": ip_listesi,
        }

    def sozluk_saldirisi(self, ip="10.0.0.200", sozluk=None, aralik=0.08):
        """
        Sözlük tabanlı brute-force saldırısı.
        Yaygın kullanıcı adı / parola kombinasyonlarını dener.
        
        Args:
            ip (str): Saldırgan IP adresi.
            sozluk (list): Kullanıcı adı listesi (None ise varsayılan kullanılır).
            aralik (float): Denemeler arası bekleme.
            
        Returns:
            dict: Saldırı istatistikleri.
        """
        R = config.Renkler
        kullanicilar = sozluk or KULLANICI_LISTESI
        toplam = len(kullanicilar) * 3  # Her kullanıcı için 3 deneme

        self._saldiri_bilgisi_yazdir("SÖZLÜK SALDIRISI", ip, toplam)

        baslangic = time.time()
        sayac = 0

        for kullanici in kullanicilar:
            # Her kullanıcı için birkaç deneme
            for _ in range(3):
                self.log_uretici.basarisiz_giris(kullanici, ip)
                sayac += 1
                time.sleep(aralik)

            # Belirli aralıklarla "Invalid user" de üret
            if random.random() < 0.3:
                self.log_uretici.gecersiz_kullanici(
                    f"{''.join(random.choices('abcdefghijk', k=6))}", ip
                )
                sayac += 1

        sure = time.time() - baslangic
        print(f"  {R.KIRMIZI}✗{R.SIFIRLA} Sözlük saldırısı tamamlandı: {sayac} deneme, {sure:.1f} saniye")

        return {"tip": "sozluk", "ip": ip, "deneme": sayac, "sure": sure}

    def _rastgele_ip(self):
        """Rastgele bir özel ağ IP adresi üretir."""
        aglar = [
            (10, random.randint(0, 255), random.randint(0, 255), random.randint(1, 254)),
            (192, 168, random.randint(0, 255), random.randint(1, 254)),
            (172, random.randint(16, 31), random.randint(0, 255), random.randint(1, 254)),
        ]
        secim = random.choice(aglar)
        return f"{secim[0]}.{secim[1]}.{secim[2]}.{secim[3]}"

    def _saldiri_bilgisi_yazdir(self, tip, ip, deneme):
        """Saldırı başlangıç bilgisini yazdırır."""
        R = config.Renkler
        print(f"\n  {R.KIRMIZI}{R.KALIN}🗡️  {tip}{R.SIFIRLA}")
        print(f"  {R.KIRMIZI}├─{R.SIFIRLA} Hedef     : {ip}")
        print(f"  {R.KIRMIZI}├─{R.SIFIRLA} Deneme    : {deneme}")
        print(f"  {R.KIRMIZI}└─{R.SIFIRLA} Başlangıç : {time.strftime('%H:%M:%S')}")


# ──────────────────────────────────────────────
# Bağımsız Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    R = config.Renkler
    print("=" * 60)
    print("  SSH BRUTE FORCE SİMÜLATÖRÜ - Bağımsız Test Modu")
    print("=" * 60)

    sim = SSHBruteForceSimulator()

    print(f"\n{R.SARI}Hızlı saldırı başlatılıyor (10 deneme)...{R.SIFIRLA}")
    sonuc = sim.hizli_saldiri(deneme_sayisi=10, aralik=0.02)
    print(f"  Sonuç: {sonuc}")

    print(f"\n{R.SARI}Toplam üretilen log satırı: {sim.log_uretici.uretilen_satir_sayisi}{R.SIFIRLA}")
