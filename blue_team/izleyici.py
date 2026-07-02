#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
İzleyici Modülü (Blue Team)
============================
auth.log dosyasını gerçek zamanlı izler ve şüpheli aktiviteleri tespit eder.
tail -f mantığıyla çalışır ve tespit edilen olayları Analizci'ye iletir.
"""

import sys
import os
import re
import time
import queue
import threading
from datetime import datetime

# Üst dizindeki config'i import et
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# ──────────────────────────────────────────────
# Regex Kalıpları
# ──────────────────────────────────────────────
IP_DESENI = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
KULLANICI_DESENI = re.compile(r'for (?:invalid user )?(\w+) from')
ZAMAN_DESENI = re.compile(r'^(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})')


class Izleyici:
    """
    Log dosyasını gerçek zamanlı izleyen sınıf.
    
    Tespit edilen şüpheli olayları bir kuyruk (queue) aracılığıyla
    Analizci modülüne iletir.
    """

    def __init__(self, log_dosyasi=None, olay_kuyrugu=None):
        """
        Args:
            log_dosyasi (str): İzlenecek log dosyasının yolu.
            olay_kuyrugu (queue.Queue): Olayların gönderileceği kuyruk.
        """
        self.log_dosyasi = log_dosyasi or config.LOG_FILE
        self.olay_kuyrugu = olay_kuyrugu or queue.Queue()
        self._durdurma_sinyali = threading.Event()
        self.tespit_sayaci = 0
        self.toplam_satir = 0

    def baslat(self):
        """
        Log dosyasını izlemeye başlar (tail -f mantığı).
        Dosyanın sonundan başlayarak yeni satırları okur.
        """
        R = config.Renkler
        print(f"{R.CYAN}{R.KALIN}[İZLEYİCİ]{R.SIFIRLA} {self.log_dosyasi} izlenmeye başlandı...")
        print(f"{R.CYAN}[İZLEYİCİ]{R.SIFIRLA} Saldırı kalıpları: {len(config.SALDIRI_KALIPLARI)} adet yüklendi")

        try:
            with open(self.log_dosyasi, "r", encoding="utf-8", errors="replace") as f:
                # Dosyanın en sonuna git
                f.seek(0, 2)

                while not self._durdurma_sinyali.is_set():
                    satir = f.readline()

                    if not satir:
                        time.sleep(0.05)
                        continue

                    self.toplam_satir += 1
                    self._satir_analiz_et(satir)

        except FileNotFoundError:
            print(f"{R.KIRMIZI}[HATA]{R.SIFIRLA} Log dosyası bulunamadı: {self.log_dosyasi}")
        except PermissionError:
            print(f"{R.KIRMIZI}[HATA]{R.SIFIRLA} Log dosyasını okumak için yetki gerekli: {self.log_dosyasi}")

    def dosyadan_oku(self):
        """
        Mevcut bir log dosyasını baştan sona okur (toplu analiz için).
        tail -f yerine tüm dosyayı tarar.
        """
        R = config.Renkler
        print(f"{R.CYAN}[İZLEYİCİ]{R.SIFIRLA} Dosya toplu taranıyor: {self.log_dosyasi}")

        try:
            with open(self.log_dosyasi, "r", encoding="utf-8", errors="replace") as f:
                for satir in f:
                    self.toplam_satir += 1
                    self._satir_analiz_et(satir)
        except FileNotFoundError:
            print(f"{R.KIRMIZI}[HATA]{R.SIFIRLA} Dosya bulunamadı: {self.log_dosyasi}")

        print(f"{R.CYAN}[İZLEYİCİ]{R.SIFIRLA} Tarama tamamlandı. "
              f"Toplam: {self.toplam_satir} satır, Tespit: {self.tespit_sayaci} olay")

    def durdur(self):
        """İzlemeyi durdurur."""
        self._durdurma_sinyali.set()
        R = config.Renkler
        print(f"{R.CYAN}[İZLEYİCİ]{R.SIFIRLA} İzleyici durduruldu. "
              f"Toplam: {self.toplam_satir} satır, Tespit: {self.tespit_sayaci} olay")

    def _satir_analiz_et(self, satir):
        """
        Tek bir log satırını analiz eder.
        Saldırı kalıplarıyla eşleşme varsa olay oluşturur.
        """
        satir = satir.strip()
        if not satir:
            return

        for kalip in config.SALDIRI_KALIPLARI:
            if kalip in satir:
                olay = self._olay_olustur(satir, kalip)
                self.olay_kuyrugu.put(olay)
                self.tespit_sayaci += 1
                self._tespit_yazdir(olay)
                break  # Bir satırda birden fazla kalıp eşleşmesin

    def _olay_olustur(self, satir, olay_tipi):
        """
        Tespit edilen satırdan yapılandırılmış bir olay nesnesi oluşturur.
        
        Returns:
            dict: Olay bilgilerini içeren sözlük.
        """
        # IP adresi çıkar
        ip_eslesme = IP_DESENI.search(satir)
        kaynak_ip = ip_eslesme.group() if ip_eslesme else "bilinmiyor"

        # Kullanıcı adı çıkar
        kullanici_eslesme = KULLANICI_DESENI.search(satir)
        kullanici_adi = kullanici_eslesme.group(1) if kullanici_eslesme else "bilinmiyor"

        # Zaman damgası çıkar
        zaman_eslesme = ZAMAN_DESENI.search(satir)
        log_zamani = zaman_eslesme.group(1) if zaman_eslesme else "bilinmiyor"

        return {
            "zaman_damgasi": datetime.now().isoformat(),
            "log_zamani": log_zamani,
            "kaynak_ip": kaynak_ip,
            "kullanici_adi": kullanici_adi,
            "olay_tipi": olay_tipi,
            "ham_satir": satir,
        }

    def _tespit_yazdir(self, olay):
        """Tespit edilen olayı renkli olarak konsola yazdırır."""
        R = config.Renkler
        print(
            f"  {R.SARI}⚡ TESPİT #{self.tespit_sayaci}{R.SIFIRLA} │ "
            f"{R.KIRMIZI}{olay['kaynak_ip']:>15}{R.SIFIRLA} │ "
            f"Kullanıcı: {R.MOR}{olay['kullanici_adi']}{R.SIFIRLA} │ "
            f"Tip: {olay['olay_tipi']}"
        )


# ──────────────────────────────────────────────
# Bağımsız Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  İZLEYİCİ - Bağımsız Test Modu")
    print("=" * 60)

    kuyruk = queue.Queue()
    izleyici = Izleyici(log_dosyasi=config.TEST_LOG_FILE, olay_kuyrugu=kuyruk)

    # Dosya varsa toplu oku, yoksa gerçek zamanlı izle
    if os.path.exists(config.TEST_LOG_FILE) and os.path.getsize(config.TEST_LOG_FILE) > 1:
        izleyici.dosyadan_oku()
        print(f"\nKuyrukta {kuyruk.qsize()} olay bekliyor.")
    else:
        print(f"Test log dosyası boş veya bulunamadı: {config.TEST_LOG_FILE}")
        print("Gerçek zamanlı izleme başlatılıyor (Ctrl+C ile durdurun)...")
        try:
            izleyici.baslat()
        except KeyboardInterrupt:
            izleyici.durdur()
