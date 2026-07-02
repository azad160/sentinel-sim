#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Çalıştırıcı
================
Red Team ve Blue Team modüllerini koordine eder.
Saldırı senaryolarını çalıştırır ve savunma sisteminin tepkisini ölçer.
"""

import sys
import os
import time
import queue
import threading

# Proje kök dizinini Python path'ine ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from blue_team.izleyici import Izleyici
from blue_team.analizci import Analizci
from blue_team.engelleyici import Engelleyici
from blue_team.raporlayici import Raporlayici
from red_team.scenarios import SaldiriSenaryolari


class TestRunner:
    """
    Sızma testi orkestratörü.
    
    Red Team saldırılarını başlatır, Blue Team savunmasını aktive eder
    ve sonuçları raporlar.
    """

    def __init__(self):
        """Test ortamını hazırlar."""
        # Test log dosyası
        self.test_log_dosyasi = config.TEST_LOG_FILE
        os.makedirs(os.path.dirname(self.test_log_dosyasi), exist_ok=True)

        # Bileşenleri başlat
        self._bilesenler_hazirla()

    def _bilesenler_hazirla(self):
        """Tüm Blue Team ve Red Team bileşenlerini oluşturur."""
        # Olay kuyruğu (İzleyici → Analizci iletişimi)
        self.olay_kuyrugu = queue.Queue()

        # Blue Team
        self.raporlayici = Raporlayici(config.RAPOR_DIZINI)
        self.engelleyici = Engelleyici(dry_run=True)
        self.analizci = Analizci(self.olay_kuyrugu, self.engelleyici, self.raporlayici)
        self.izleyici = Izleyici(self.test_log_dosyasi, self.olay_kuyrugu)

        # Red Team
        self.senaryolar = SaldiriSenaryolari(self.test_log_dosyasi)

        # Thread'ler
        self._blue_team_threads = []

    def calistir(self):
        """Ana çalıştırma döngüsü - menü göster ve senaryo çalıştır."""
        self._banner_yazdir()

        while True:
            secim = self.menu_goster()

            if secim == "0":
                R = config.Renkler
                print(f"\n  {R.YESIL}Güvenlik testi aracından çıkılıyor. Güvende kalın! 🛡️{R.SIFIRLA}\n")
                break
            elif secim in ("1", "2", "3", "4", "5"):
                self.senaryo_calistir(int(secim))
            elif secim == "6":
                self.ozel_saldiri()
            else:
                print("  ❌ Geçersiz seçim. Lütfen 0-6 arası bir sayı girin.")

    def menu_goster(self):
        """Etkileşimli menüyü gösterir ve kullanıcı seçimini döndürür."""
        R = config.Renkler
        print(f"""
{R.KALIN}{R.CYAN}╔══════════════════════════════════════════════════════════╗
║       🛡️  Ubuntu Güvenlik Sızma Testi Aracı  🛡️         ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  {R.KIRMIZI}1.{R.CYAN} Senaryo 1: Klasik Brute Force Saldırısı             ║
║  {R.KIRMIZI}2.{R.CYAN} Senaryo 2: Dağıtık Saldırı (Botnet)                 ║
║  {R.KIRMIZI}3.{R.CYAN} Senaryo 3: Gizli / Yavaş Saldırı                    ║
║  {R.KIRMIZI}4.{R.CYAN} Senaryo 4: Karışık Trafik (Normal + Saldırı)        ║
║  {R.KIRMIZI}5.{R.CYAN} Senaryo 5: Tam Test (Tüm Senaryolar)                ║
║  {R.SARI}6.{R.CYAN} Özel Saldırı Yapılandırması                         ║
║                                                          ║
║  {R.YESIL}0.{R.CYAN} Çıkış                                                ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝{R.SIFIRLA}
""")
        return input(f"  {R.KALIN}Seçiminiz ▶ {R.SIFIRLA}").strip()

    def senaryo_calistir(self, senaryo_no):
        """
        Belirtilen senaryoyu çalıştırır.
        
        1. Test log dosyasını temizler
        2. Blue Team'i ayrı thread'lerde başlatır
        3. Red Team senaryosunu çalıştırır
        4. Blue Team'in işlemini tamamlamasını bekler
        5. Sonuçları raporlar
        
        Args:
            senaryo_no (int): Çalıştırılacak senaryo numarası (1-5).
        """
        R = config.Renkler

        # Ortamı temizle
        self._temizle()

        print(f"\n{'═' * 58}")
        print(f"{R.KALIN}  🚀 SENARYO {senaryo_no} BAŞLATILIYOR...{R.SIFIRLA}")
        print(f"{'═' * 58}")

        # ─── Blue Team'i başlat ───
        print(f"\n{R.MAVI}{R.KALIN}  ── BLUE TEAM (SAVUNMA) AKTİF ──{R.SIFIRLA}\n")

        izleyici_thread = threading.Thread(
            target=self.izleyici.baslat,
            name="Izleyici",
            daemon=True
        )
        analizci_thread = threading.Thread(
            target=self.analizci.analiz_baslat,
            name="Analizci",
            daemon=True
        )

        izleyici_thread.start()
        analizci_thread.start()
        self._blue_team_threads = [izleyici_thread, analizci_thread]

        # Blue Team'in hazırlanmasını bekle
        time.sleep(0.5)

        # ─── Red Team'i çalıştır ───
        print(f"\n{R.KIRMIZI}{R.KALIN}  ── RED TEAM (SALDIRI) AKTİF ──{R.SIFIRLA}\n")

        senaryo_fonksiyonlari = {
            1: self.senaryolar.senaryo_1_klasik_brute_force,
            2: self.senaryolar.senaryo_2_dagitik_saldiri,
            3: self.senaryolar.senaryo_3_gizli_saldiri,
            4: self.senaryolar.senaryo_4_karisik_trafik,
            5: self.senaryolar.senaryo_5_tam_test,
        }

        fonksiyon = senaryo_fonksiyonlari.get(senaryo_no)
        if fonksiyon:
            fonksiyon()

        # ─── Blue Team'in işlemini tamamlamasını bekle ───
        print(f"\n{R.SARI}  ⏳ Blue Team kalan olayları işliyor...{R.SIFIRLA}")
        time.sleep(2)

        # ─── Durdur ve raporla ───
        self.izleyici.durdur()
        self.analizci.durdur()

        # Sonuçları yazdır
        print(f"\n{'═' * 58}")
        print(f"{R.KALIN}  📊 SONUÇLAR{R.SIFIRLA}")
        print(f"{'═' * 58}")

        self.raporlayici.ozet_yazdir()
        self.engelleyici.liste_goster()

        # JSON rapor kaydet
        rapor_yolu = self.raporlayici.json_rapor_kaydet()

        # Tespit oranı
        self._tespit_orani_yazdir()

        print(f"\n{R.YESIL}  ✓ Senaryo {senaryo_no} tamamlandı.{R.SIFIRLA}")
        print(f"{'═' * 58}\n")

    def ozel_saldiri(self):
        """Kullanıcının özel saldırı parametreleri belirlemesine olanak tanır."""
        R = config.Renkler
        print(f"\n{R.KALIN}  ⚙️  ÖZEL SALDIRI YAPILANDIRMASI{R.SIFIRLA}")
        print(f"  {'─' * 40}")

        try:
            ip = input(f"  Saldırgan IP adresi [{R.CYAN}10.0.0.50{R.SIFIRLA}]: ").strip() or "10.0.0.50"
            deneme = input(f"  Deneme sayısı [{R.CYAN}30{R.SIFIRLA}]: ").strip() or "30"
            hiz = input(f"  Hız ({R.CYAN}hizli{R.SIFIRLA}/{R.CYAN}yavas{R.SIFIRLA}) [{R.CYAN}hizli{R.SIFIRLA}]: ").strip() or "hizli"

            deneme = int(deneme)
            aralik = 0.05 if hiz == "hizli" else 2.0

            # Ortamı temizle
            self._temizle()

            # Blue Team başlat
            izleyici_thread = threading.Thread(target=self.izleyici.baslat, daemon=True)
            analizci_thread = threading.Thread(target=self.analizci.analiz_baslat, daemon=True)
            izleyici_thread.start()
            analizci_thread.start()
            time.sleep(0.5)

            # Saldırı çalıştır
            from red_team.ssh_brute_sim import SSHBruteForceSimulator
            sim = SSHBruteForceSimulator(self.senaryolar.log_uretici)

            if hiz == "hizli":
                sim.hizli_saldiri(ip=ip, deneme_sayisi=deneme, aralik=aralik)
            else:
                sim.yavas_saldiri(ip=ip, deneme_sayisi=deneme, aralik=aralik)

            time.sleep(2)
            self.izleyici.durdur()
            self.analizci.durdur()

            self.raporlayici.ozet_yazdir()
            self.engelleyici.liste_goster()
            self.raporlayici.json_rapor_kaydet()
            self._tespit_orani_yazdir()

        except ValueError:
            print(f"  {R.KIRMIZI}Geçersiz giriş!{R.SIFIRLA}")
        except KeyboardInterrupt:
            print(f"\n  {R.SARI}İptal edildi.{R.SIFIRLA}")

    def _temizle(self):
        """Tüm bileşenleri sıfırlar ve test log dosyasını temizler."""
        # Test log dosyasını temizle
        with open(self.test_log_dosyasi, "w") as f:
            f.write("")

        # Bileşenleri yeniden oluştur
        self._bilesenler_hazirla()

    def _tespit_orani_yazdir(self):
        """Tespit oranını hesaplayıp yazdırır."""
        R = config.Renkler

        uretilen_saldiri = self.senaryolar.log_uretici.uretilen_saldiri_sayisi
        toplam_satir = self.senaryolar.log_uretici.uretilen_satir_sayisi
        tespit = self.izleyici.tespit_sayaci

        if uretilen_saldiri > 0:
            oran = (tespit / uretilen_saldiri) * 100
            renk = R.YESIL if oran > 70 else R.SARI if oran > 40 else R.KIRMIZI

            print(f"\n  {R.KALIN}📈 TESPİT ORANI:{R.SIFIRLA}")
            print(f"  ├─ Toplam üretilen satır: {toplam_satir}")
            print(f"  ├─ Üretilen saldırı logu: {uretilen_saldiri}")
            print(f"  ├─ Tespit edilen olay   : {tespit}")
            print(f"  ├─ Engellenen IP sayısı  : {self.engelleyici.engellenen_ip_sayisi}")
            print(f"  └─ Tespit oranı         : {renk}{R.KALIN}{oran:.1f}%{R.SIFIRLA}")

            if oran < 100:
                print(f"      {R.CYAN}ℹ️  Not: Başarılı girişler ve normal trafik sayılmaz{R.SIFIRLA}")

    def _banner_yazdir(self):
        """Başlangıç ASCII art banner'ı yazdırır."""
        R = config.Renkler
        print(f"""{R.KIRMIZI}{R.KALIN}

  ░██████╗██╗███████╗███╗   ███╗ █████╗ 
  ██╔════╝██║╚══███╔╝████╗ ████║██╔══██╗
  ╚█████╗ ██║  ███╔╝ ██╔████╔██║███████║
   ╚═══██╗██║ ███╔╝  ██║╚██╔╝██║██╔══██║
  ██████╔╝██║███████╗██║ ╚═╝ ██║██║  ██║
  ╚═════╝ ╚═╝╚══════╝╚═╝     ╚═╝╚═╝  ╚═╝
         {R.CYAN}TESTİ - Ubuntu Güvenlik Test Aracı{R.SIFIRLA}

  {R.KALIN}Sürüm   :{R.SIFIRLA} 1.0.0
  {R.KALIN}Amaç    :{R.SIFIRLA} Güvenlik izleyici sistemini sızma testine tabi tutmak
  {R.KALIN}Mod     :{R.SIFIRLA} {R.YESIL}Simülasyon (Güvenli){R.SIFIRLA}
  {R.KALIN}Platform:{R.SIFIRLA} Ubuntu / Linux
{"═" * 58}""")


# ──────────────────────────────────────────────
# Ana Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    try:
        runner = TestRunner()
        runner.calistir()
    except KeyboardInterrupt:
        R = config.Renkler
        print(f"\n\n  {R.SARI}Program kullanıcı tarafından sonlandırıldı.{R.SIFIRLA}\n")
