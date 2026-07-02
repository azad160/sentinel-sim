#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Saldırı Senaryoları (Red Team)
================================
Hazır saldırı senaryoları - tek komutla çeşitli saldırı simülasyonları çalıştırır.
"""

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from red_team.fake_log_generator import SahteLogUretici
from red_team.ssh_brute_sim import SSHBruteForceSimulator
from red_team.port_scan_sim import PortTaramaSimulator


class SaldiriSenaryolari:
    """
    Hazır saldırı senaryoları yöneticisi.
    
    Her senaryo farklı bir saldırı tekniğini veya kombinasyonunu simüle eder.
    """

    def __init__(self, hedef_log_dosyasi=None):
        """
        Args:
            hedef_log_dosyasi (str): Logların yazılacağı hedef dosya.
        """
        self.hedef_dosya = hedef_log_dosyasi or config.TEST_LOG_FILE
        self.log_uretici = SahteLogUretici(self.hedef_dosya)
        self.ssh_sim = SSHBruteForceSimulator(self.log_uretici)
        self.port_sim = PortTaramaSimulator(self.log_uretici)

    def senaryo_1_klasik_brute_force(self):
        """
        Senaryo 1: Klasik Brute Force Saldırısı
        
        Tek bir IP adresinden hızlı ve agresif SSH brute-force saldırısı.
        Gerçek dünyada en sık karşılaşılan saldırı türüdür.
        
        Returns:
            dict: Saldırı istatistikleri.
        """
        self._senaryo_basligi_yazdir(
            1,
            "KLASİK BRUTE FORCE SALDIRISI",
            "Tek IP'den hızlı SSH brute-force saldırısı.\n"
            "    │ Saldırgan 10.0.0.50 IP'sinden saniyede ~20 deneme yapacak.\n"
            "    │ Toplam 50 deneme ile root, admin gibi yaygın kullanıcıları hedefleyecek."
        )

        sonuc = self.ssh_sim.hizli_saldiri(
            ip="10.0.0.50",
            deneme_sayisi=50,
            aralik=0.05
        )

        self._senaryo_bitis_yazdir(1, sonuc)
        return sonuc

    def senaryo_2_dagitik_saldiri(self):
        """
        Senaryo 2: Dağıtık Saldırı (Botnet Simülasyonu)
        
        Birden fazla IP adresinden koordineli saldırı.
        Botnet kullanılarak gerçekleştirilen saldırıları simüle eder.
        
        Returns:
            dict: Saldırı istatistikleri.
        """
        self._senaryo_basligi_yazdir(
            2,
            "DAĞITIK SALDIRI (BOTNET)",
            "20 farklı IP'den koordineli brute-force saldırısı.\n"
            "    │ Her bot 5 deneme yapacak = toplam 100 saldırı girişimi.\n"
            "    │ Bu senaryo, IP bazlı engellemenin etkinliğini test eder."
        )

        sonuc = self.ssh_sim.dagitik_saldiri(
            ip_sayisi=20,
            ip_basina_deneme=5,
            aralik=0.05
        )

        self._senaryo_bitis_yazdir(2, sonuc)
        return sonuc

    def senaryo_3_gizli_saldiri(self):
        """
        Senaryo 3: Gizli / Yavaş Saldırı (Low & Slow)
        
        Tespit sistemlerini atlatmayı amaçlayan yavaş ve düşük profilli saldırı.
        Deneme aralıkları uzun tutularak alarm eşiklerinin altında kalmaya çalışır.
        
        Returns:
            dict: Saldırı istatistikleri.
        """
        self._senaryo_basligi_yazdir(
            3,
            "GİZLİ / YAVAŞ SALDIRI (LOW & SLOW)",
            "Tek IP'den yavaş tempolu saldırı (her 2-3 saniyede bir deneme).\n"
            "    │ 15 deneme yapılacak, toplam süre ~40 saniye.\n"
            "    │ Bu senaryo, zaman penceresi tabanlı tespitin etkinliğini test eder."
        )

        sonuc = self.ssh_sim.yavas_saldiri(
            ip="10.0.0.100",
            deneme_sayisi=15,
            aralik=2.0
        )

        self._senaryo_bitis_yazdir(3, sonuc)
        return sonuc

    def senaryo_4_karisik_trafik(self):
        """
        Senaryo 4: Karışık Trafik (Normal + Saldırı)
        
        Normal giriş trafiğinin arasına karıştırılmış saldırı denemeleri.
        False-positive oranını test eder.
        
        Returns:
            dict: Saldırı istatistikleri.
        """
        R = config.Renkler
        self._senaryo_basligi_yazdir(
            4,
            "KARIŞIK TRAFİK",
            "Normal kullanıcı girişleri arasına serpiştirilmiş saldırılar.\n"
            "    │ 10 başarılı normal giriş + 3 farklı IP'den 30 saldırı denemesi.\n"
            "    │ Bu senaryo, false-positive oranını ve ayrım yeteneğini test eder."
        )

        saldiri_ipleri = ["10.0.0.200", "10.0.0.201", "10.0.0.202"]
        normal_ipler = ["192.168.1.10", "192.168.1.20", "192.168.1.30"]
        baslangic = time.time()
        saldiri_sayisi = 0
        normal_sayisi = 0

        # Karışık trafik üret
        for i in range(40):
            if i % 4 == 0 and normal_sayisi < 10:
                # Normal giriş
                ip = normal_ipler[normal_sayisi % len(normal_ipler)]
                self.log_uretici.basarili_giris("mesutktas", ip)
                normal_sayisi += 1
                print(f"    {R.YESIL}✓{R.SIFIRLA} Normal giriş: mesutktas@{ip}")
            else:
                # Saldırı denemesi
                ip = saldiri_ipleri[saldiri_sayisi % len(saldiri_ipleri)]
                kullanicilar = ["root", "admin", "test", "ubuntu", "guest"]
                kullanici = kullanicilar[saldiri_sayisi % len(kullanicilar)]
                self.log_uretici.basarisiz_giris(kullanici, ip)
                saldiri_sayisi += 1

            time.sleep(0.08)

        sure = time.time() - baslangic
        sonuc = {
            "tip": "karisik",
            "normal_giris": normal_sayisi,
            "saldiri_deneme": saldiri_sayisi,
            "toplam": normal_sayisi + saldiri_sayisi,
            "sure": sure,
        }

        print(f"\n  {R.YESIL}Normal girişler:{R.SIFIRLA} {normal_sayisi}")
        print(f"  {R.KIRMIZI}Saldırı denemeleri:{R.SIFIRLA} {saldiri_sayisi}")

        self._senaryo_bitis_yazdir(4, sonuc)
        return sonuc

    def senaryo_5_tam_test(self):
        """
        Senaryo 5: Tam Test (Tüm Senaryolar)
        
        Tüm senaryoları sırayla çalıştırarak kapsamlı bir test yapar.
        
        Returns:
            list: Tüm senaryo sonuçları.
        """
        R = config.Renkler
        self._senaryo_basligi_yazdir(
            5,
            "TAM TEST (TÜM SENARYOLAR)",
            "Tüm saldırı senaryoları sırasıyla çalıştırılacak.\n"
            "    │ 4 farklı saldırı tekniği + port tarama testi.\n"
            "    │ Kapsamlı güvenlik değerlendirmesi."
        )

        sonuclar = []

        # Senaryo 1
        print(f"\n{'─' * 50}")
        sonuclar.append(self.senaryo_1_klasik_brute_force())
        time.sleep(1)

        # Senaryo 2
        print(f"\n{'─' * 50}")
        sonuclar.append(self.senaryo_2_dagitik_saldiri())
        time.sleep(1)

        # Port tarama ek testi
        print(f"\n{'─' * 50}")
        print(f"\n  {R.MOR}{R.KALIN}🔍 EK: PORT TARAMA TESTİ{R.SIFIRLA}")
        sonuclar.append(self.port_sim.syn_tarama(ip="10.0.0.80"))
        time.sleep(1)

        # Senaryo 4
        print(f"\n{'─' * 50}")
        sonuclar.append(self.senaryo_4_karisik_trafik())

        # Genel özet
        print(f"\n{'═' * 58}")
        print(f"{R.KALIN}  📋 TAM TEST TAMAMLANDI{R.SIFIRLA}")
        print(f"  Toplam üretilen log satırı: {R.KALIN}{self.log_uretici.uretilen_satir_sayisi}{R.SIFIRLA}")
        print(f"{'═' * 58}")

        return sonuclar

    def _senaryo_basligi_yazdir(self, numara, isim, aciklama):
        """Senaryo başlık banner'ı yazdırır."""
        R = config.Renkler
        print(f"""
{R.KALIN}╔══════════════════════════════════════════════════════════╗
║  📌 SENARYO {numara}: {isim:<42}║
╠══════════════════════════════════════════════════════════╣{R.SIFIRLA}
    │ {aciklama}
{R.KALIN}╚══════════════════════════════════════════════════════════╝{R.SIFIRLA}""")

    def _senaryo_bitis_yazdir(self, numara, sonuc):
        """Senaryo bitiş mesajı yazdırır."""
        R = config.Renkler
        print(f"\n  {R.YESIL}{'─' * 40}{R.SIFIRLA}")
        print(f"  {R.YESIL}✓ Senaryo {numara} tamamlandı.{R.SIFIRLA}")


# ──────────────────────────────────────────────
# Bağımsız Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    R = config.Renkler
    print("=" * 60)
    print("  SALDIRI SENARYOLARI - Bağımsız Test Modu")
    print("=" * 60)

    senaryolar = SaldiriSenaryolari()

    print(f"\n{R.SARI}Senaryo 1 çalıştırılıyor...{R.SIFIRLA}")
    sonuc = senaryolar.senaryo_1_klasik_brute_force()
    print(f"\n  Sonuç: {sonuc}")
    print(f"  Toplam log satırı: {senaryolar.log_uretici.uretilen_satir_sayisi}")
