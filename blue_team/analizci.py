#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizci Modülü (Blue Team)
============================
IP bazlı tehdit analizi ve skorlama yapar.
İzleyici'den gelen olayları değerlendirir ve tehdit seviyesini belirler.
"""

import sys
import os
import time
import queue
import threading
from datetime import datetime, timedelta
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class Analizci:
    """
    Tehdit analiz motoru.
    
    IP bazlı olay takibi yapar, tehdit skoru hesaplar ve
    eşik aşıldığında Engelleyici ve Raporlayıcı'yı tetikler.
    """

    def __init__(self, olay_kuyrugu, engelleyici=None, raporlayici=None):
        """
        Args:
            olay_kuyrugu (queue.Queue): İzleyici'den olayların geldiği kuyruk.
            engelleyici: Engelleyici modülü instance'ı.
            raporlayici: Raporlayıcı modülü instance'ı.
        """
        self.olay_kuyrugu = olay_kuyrugu
        self.engelleyici = engelleyici
        self.raporlayici = raporlayici
        self._durdurma_sinyali = threading.Event()

        # IP bazlı olay kayıtları: {ip: [olay_listesi]}
        self.ip_kayitlari = defaultdict(list)
        # Her IP için en son belirlenen tehdit seviyesi
        self.ip_tehdit_seviyeleri = {}
        # Analiz edilen toplam olay sayısı
        self.toplam_analiz = 0

    def analiz_baslat(self):
        """
        Kuyruktan olayları alarak sürekli analiz yapar.
        Ayrı bir thread'de çalıştırılmak üzere tasarlanmıştır.
        """
        R = config.Renkler
        print(f"{R.MAVI}{R.KALIN}[ANALİZCİ]{R.SIFIRLA} Tehdit analiz motoru başlatıldı.")

        while not self._durdurma_sinyali.is_set():
            try:
                olay = self.olay_kuyrugu.get(timeout=0.5)
                self.analiz_et(olay)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"{R.KIRMIZI}[ANALİZCİ HATA]{R.SIFIRLA} {e}")

    def analiz_et(self, olay):
        """
        Tek bir olayı analiz eder ve tehdit değerlendirmesi yapar.
        
        Args:
            olay (dict): İzleyici'den gelen olay sözlüğü.
            
        Returns:
            dict: Analiz sonucunu içeren sözlük.
        """
        ip = olay.get("kaynak_ip", "bilinmiyor")
        if ip == "bilinmiyor":
            return None

        self.toplam_analiz += 1

        # Olayı IP kaydına ekle
        self.ip_kayitlari[ip].append(olay)

        # Zaman penceresi dışındaki eski olayları temizle
        self._eski_olaylari_temizle(ip)

        # Tehdit skoru hesapla
        tehdit_skoru = self.tehdit_skoru_hesapla(ip)
        tehdit_seviyesi = self.tehdit_seviyesi_belirle(tehdit_skoru)
        self.ip_tehdit_seviyeleri[ip] = tehdit_seviyesi

        # Sonuç sözlüğü
        sonuc = {
            "ip": ip,
            "tehdit_skoru": tehdit_skoru,
            "tehdit_seviyesi": tehdit_seviyesi,
            "olay_sayisi": len(self.ip_kayitlari[ip]),
            "olay": olay,
        }

        # Raporlayıcıya bildir
        if self.raporlayici:
            self.raporlayici.olay_kaydet(olay, tehdit_seviyesi, tehdit_skoru)

        # Yüksek tehdit → Engelleyici'yi tetikle
        if tehdit_seviyesi in ("YUKSEK", "KRITIK"):
            self._yuksek_tehdit_aksiyonu(ip, tehdit_seviyesi, tehdit_skoru)

        return sonuc

    def tehdit_skoru_hesapla(self, ip):
        """
        Belirli bir IP için tehdit skoru hesaplar.
        
        Puanlama kriterleri:
        - Temel puan: Zaman penceresi içindeki olay sayısı
        - +3 puan: Birden fazla saldırı tipi tespit edildi
        - +2 puan: Saniyede 1'den fazla deneme (hızlı saldırı)
        - +5 puan: root kullanıcısı hedef alındı
        
        Args:
            ip (str): Değerlendirilecek IP adresi.
            
        Returns:
            int: Toplam tehdit skoru.
        """
        olaylar = self.ip_kayitlari.get(ip, [])
        if not olaylar:
            return 0

        # Temel puan: olay sayısı
        puan = len(olaylar)

        # Çeşitlilik bonusu: farklı saldırı tipleri
        saldiri_tipleri = set(o.get("olay_tipi", "") for o in olaylar)
        if len(saldiri_tipleri) > 1:
            puan += 3

        # Hız bonusu: hızlı saldırı tespiti
        if len(olaylar) >= 2:
            try:
                ilk_zaman = datetime.fromisoformat(olaylar[0]["zaman_damgasi"])
                son_zaman = datetime.fromisoformat(olaylar[-1]["zaman_damgasi"])
                gecen_sure = (son_zaman - ilk_zaman).total_seconds()
                if gecen_sure > 0 and len(olaylar) / gecen_sure > 1:
                    puan += 2
            except (ValueError, KeyError):
                pass

        # Root hedef bonusu
        root_hedefli = any(o.get("kullanici_adi") == "root" for o in olaylar)
        if root_hedefli:
            puan += 5

        return puan

    def tehdit_seviyesi_belirle(self, skor):
        """
        Skora göre tehdit seviyesini belirler.
        
        Args:
            skor (int): Tehdit skoru.
            
        Returns:
            str: Tehdit seviyesi (DUSUK/ORTA/YUKSEK/KRITIK).
        """
        if skor >= 10:
            return "KRITIK"
        elif skor >= 7:
            return "YUKSEK"
        elif skor >= 4:
            return "ORTA"
        elif skor >= 1:
            return "DUSUK"
        return "DUSUK"

    def ozet_rapor(self):
        """
        Tüm izlenen IP'lerin özet raporunu döndürür.
        
        Returns:
            dict: IP bazlı özet bilgiler.
        """
        ozet = {}
        for ip, olaylar in self.ip_kayitlari.items():
            skor = self.tehdit_skoru_hesapla(ip)
            seviye = self.tehdit_seviyesi_belirle(skor)
            saldiri_tipleri = set(o.get("olay_tipi", "") for o in olaylar)
            kullanicilar = set(o.get("kullanici_adi", "") for o in olaylar)

            ozet[ip] = {
                "olay_sayisi": len(olaylar),
                "tehdit_skoru": skor,
                "tehdit_seviyesi": seviye,
                "saldiri_tipleri": list(saldiri_tipleri),
                "hedef_kullanicilar": list(kullanicilar),
            }
        return ozet

    def durdur(self):
        """Analiz motorunu durdurur."""
        self._durdurma_sinyali.set()
        R = config.Renkler
        print(f"{R.MAVI}[ANALİZCİ]{R.SIFIRLA} Motor durduruldu. "
              f"Toplam {self.toplam_analiz} olay analiz edildi.")

    def _eski_olaylari_temizle(self, ip):
        """Zaman penceresi dışındaki olayları temizler."""
        simdi = datetime.now()
        pencere = timedelta(seconds=config.ZAMAN_PENCERESI)

        self.ip_kayitlari[ip] = [
            o for o in self.ip_kayitlari[ip]
            if self._olay_zamaninda_mi(o, simdi, pencere)
        ]

    def _olay_zamaninda_mi(self, olay, simdi, pencere):
        """Olayın zaman penceresi içinde olup olmadığını kontrol eder."""
        try:
            olay_zamani = datetime.fromisoformat(olay["zaman_damgasi"])
            return (simdi - olay_zamani) <= pencere
        except (ValueError, KeyError):
            return True  # Parse edilemezse sakla

    def _yuksek_tehdit_aksiyonu(self, ip, seviye, skor):
        """Yüksek seviye tehditlerde otomatik aksiyon alır."""
        R = config.Renkler

        if seviye == "KRITIK":
            print(f"\n{R.KIRMIZI_ARKA}{R.BEYAZ}{R.KALIN}"
                  f"  🚨 KRİTİK TEHDİT ALARMI 🚨  "
                  f"{R.SIFIRLA}")
            print(f"{R.KIRMIZI}{R.KALIN}"
                  f"  IP: {ip} | Skor: {skor} | Otomatik engelleme tetikleniyor!"
                  f"{R.SIFIRLA}\n")
        else:
            print(f"{R.KIRMIZI}  🔴 YÜKSEK TEHDİT: {ip} | Skor: {skor}{R.SIFIRLA}")

        # Engelleyici varsa IP'yi engelle
        if self.engelleyici:
            self.engelleyici.engelle(ip, seviye)

        # Raporlayıcıda alarm oluştur
        if self.raporlayici and seviye == "KRITIK":
            self.raporlayici.alarm_olustur(
                {"kaynak_ip": ip, "tehdit_skoru": skor}, seviye
            )


# ──────────────────────────────────────────────
# Bağımsız Çalıştırma
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  ANALİZCİ - Bağımsız Test Modu")
    print("=" * 60)

    kuyruk = queue.Queue()
    analizci = Analizci(kuyruk)

    # Test olayları ekle
    test_olaylari = [
        {"zaman_damgasi": datetime.now().isoformat(), "kaynak_ip": "192.168.1.100",
         "kullanici_adi": "root", "olay_tipi": "Failed password", "ham_satir": "test"},
        {"zaman_damgasi": datetime.now().isoformat(), "kaynak_ip": "192.168.1.100",
         "kullanici_adi": "admin", "olay_tipi": "Invalid user", "ham_satir": "test"},
        {"zaman_damgasi": datetime.now().isoformat(), "kaynak_ip": "10.0.0.5",
         "kullanici_adi": "test", "olay_tipi": "Failed password", "ham_satir": "test"},
    ]

    for olay in test_olaylari:
        sonuc = analizci.analiz_et(olay)
        if sonuc:
            print(f"  → IP: {sonuc['ip']} | Skor: {sonuc['tehdit_skoru']} | "
                  f"Seviye: {sonuc['tehdit_seviyesi']}")

    print("\n--- Özet Rapor ---")
    for ip, bilgi in analizci.ozet_rapor().items():
        print(f"  {ip}: {bilgi}")
