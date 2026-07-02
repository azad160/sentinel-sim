# 🛡️ Ubuntu Güvenlik Sızma Testi Aracı

Kendi güvenlik izleyici sisteminizi test etmek için tasarlanmış kapsamlı bir **penetrasyon testi (pentest)** simülasyon aracı.

> ⚠️ **YASAL UYARI:** Bu araç yalnızca **kendi sisteminizde** eğitim ve test amaçlı kullanılmak üzere tasarlanmıştır. Yetkisiz sistemlere karşı kullanılması yasalara aykırıdır.

## 🏗️ Mimari

```
┌─────────────────────────────────┐     ┌─────────────────────────────────┐
│         RED TEAM (Saldırı)      │     │        BLUE TEAM (Savunma)      │
│                                 │     │                                 │
│  🗡️ SSH Brute Force Simülatörü  │     │  👁️ İzleyici (Log Monitor)       │
│  🔍 Port Tarama Simülatörü     │────▶│  🧠 Analizci (Tehdit Analizi)   │
│  📝 Sahte Log Üretici          │     │  🛡️ Engelleyici (IP Bloklama)   │
│  📋 Hazır Senaryolar           │     │  📊 Raporlayıcı (Alarm/Rapor)  │
└─────────────────────────────────┘     └─────────────────────────────────┘
              │                                        │
              └──────── test_log/auth.log ─────────────┘
```

## 📦 Gereksinimler

- **Python 3.6+** (harici bağımlılık yok!)
- İşletim sistemi: Ubuntu / Linux (Windows'ta simülasyon modunda çalışır)

## 🚀 Hızlı Başlangıç

```bash
# Projeyi çalıştır
cd ubuntu_guvenlik_testi
python tests/test_runner.py
```

Etkileşimli menü açılacaktır:

```
╔══════════════════════════════════════════════════════════╗
║       🛡️  Ubuntu Güvenlik Sızma Testi Aracı  🛡️         ║
╠══════════════════════════════════════════════════════════╣
║  1. Senaryo 1: Klasik Brute Force Saldırısı             ║
║  2. Senaryo 2: Dağıtık Saldırı (Botnet)                 ║
║  3. Senaryo 3: Gizli / Yavaş Saldırı                    ║
║  4. Senaryo 4: Karışık Trafik (Normal + Saldırı)        ║
║  5. Senaryo 5: Tam Test (Tüm Senaryolar)                ║
║  6. Özel Saldırı Yapılandırması                         ║
║  0. Çıkış                                                ║
╚══════════════════════════════════════════════════════════╝
```

## 📋 Saldırı Senaryoları

| # | Senaryo | Açıklama | Tespit Zorluğu |
|---|---------|----------|----------------|
| 1 | Klasik Brute Force | Tek IP'den hızlı deneme (50 deneme, ~0.05s aralik) | 🟢 Kolay |
| 2 | Dağıtık Saldırı | 20 farklı IP'den koordineli saldırı (botnet) | 🟡 Orta |
| 3 | Gizli Saldırı | Yavaş tempolu, düşük profilli (2s aralık) | 🔴 Zor |
| 4 | Karışık Trafik | Normal giriş + saldırı karışımı (false-positive testi) | 🔴 Zor |
| 5 | Tam Test | Tüm senaryoları sırayla çalıştırır | ⚫ Kapsamlı |

## 🧠 Tehdit Skorlama

| Seviye | Skor Aralığı | Aksiyon |
|--------|-------------|---------|
| 🔵 DÜŞÜK | 1-3 | Kayıt tutulur |
| 🟡 ORTA | 4-6 | Uyarı verilir |
| 🔴 YÜKSEK | 7-9 | IP otomatik engellenir |
| 🚨 KRİTİK | 10+ | IP engellenir + alarm verilir |

**Skor Hesaplama:**
- Temel puan = zaman penceresi içindeki olay sayısı
- +3 puan: Birden fazla saldırı tipi tespit edilirse
- +2 puan: Saniyede 1'den fazla deneme (hızlı saldırı)
- +5 puan: root kullanıcısı hedef alınırsa

## 📁 Proje Yapısı

```
ubuntu_guvenlik_testi/
├── config.py                     # Ortak yapılandırma
├── README.md                     # Bu dosya
├── blue_team/                    # 🔵 Savunma modülleri
│   ├── izleyici.py               # Log izleyici (tail -f)
│   ├── analizci.py               # Tehdit analizi ve skorlama
│   ├── engelleyici.py            # IP engelleme (simülasyon)
│   └── raporlayici.py            # Alarm ve raporlama
├── red_team/                     # 🔴 Saldırı simülasyonu
│   ├── fake_log_generator.py     # Sahte auth.log üretici
│   ├── ssh_brute_sim.py          # SSH brute-force simülatörü
│   ├── port_scan_sim.py          # Port tarama simülatörü
│   └── scenarios.py              # Hazır saldırı senaryoları
├── tests/                        # 🧪 Test ortamı
│   ├── test_runner.py            # Ana test çalıştırıcı
│   └── test_log/
│       └── auth.log              # Simülasyon log dosyası
└── raporlar/                     # 📊 JSON raporlar (otomatik oluşturulur)
```

## 🔧 Modüllerin Ayrı Kullanımı

Her modül bağımsız olarak da çalıştırılabilir:

```bash
# Sadece izleyiciyi test et
python blue_team/izleyici.py

# Sadece engelleyiciyi test et
python blue_team/engelleyici.py

# Sadece log üreticiyi çalıştır
python red_team/fake_log_generator.py

# Sadece brute-force simülasyonu
python red_team/ssh_brute_sim.py
```

## 📄 Lisans

MIT License - Eğitim ve kişisel kullanım için serbesttir.
