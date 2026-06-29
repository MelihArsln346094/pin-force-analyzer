# 📌 Pin Force Analyzer (Pin Kuvveti Analizörü) - v2.0 (Profesyonel Sürüm)

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange.svg?style=for-the-badge)](https://docs.python.org/3/library/tkinter.html)
[![PyQt5](https://img.shields.io/badge/GUI-PyQt5-green.svg?style=for-the-badge&logo=qt&logoColor=white)](https://pypi.org/project/PyQt5/)
[![Matplotlib](https://img.shields.io/badge/Plotting-Matplotlib-blueviolet.svg?style=for-the-badge)](https://matplotlib.org/)

**Pin Force Analyzer**, mekanik pim çakma/presleme (driving/pressing) işlemlerinde oluşan kuvvet, zaman ve yol (deplasman) verilerini analiz etmek, kalite standartlarını denetlemek ve süreç kalitesini doğrulamak amacıyla geliştirilmiş **profesyonel bir mühendislik ve kalite kontrol yazılımıdır**.

Uygulama, hem hafif ve sıfır kurulum gerektiren yerleşik **Tkinter** arayüzünü hem de modern, şık ve gelişmiş özellikler barındıran **PyQt5** arayüzünü bir arada sunar. PyQt5 sistemi kurulu değilse uygulama çökmeden otomatik olarak Tkinter tabanlı arayüze geçiş yapar.

---

## 🚀 Öne Çıkan Özellikler (v2.0)

- 📐 **Kalite Tolerans Limitleri (PASS/FAIL):**
  - Süreç kalitesini ölçmek amacıyla kullanıcı arayüzünden **Tepe Kuvveti (N)** ve **Harcanan Enerji (N·mm)** için alt ve üst limitler belirlenebilir.
  - Her bir çakma işlemi bu limitlere göre otomatik olarak **PASS** (Kabul) veya **FAIL** (Red) şeklinde etiketlenir.
- 📊 **Süreç İstatistikleri Paneli (Dashboard):**
  - **Toplam Çakma Sayısı**
  - **Başarı Oranı (Yield %):** Toplam başarılı çakmaların oranı.
  - **Ortalama Tepe Kuvveti (N)** ve **Ortalama Harcanan Enerji (N·mm)** değerlerini anlık olarak kartlar halinde gösterir.
- 📋 **İnteraktif Veri Tablosu:**
  - Analiz edilen tüm çakma işlemlerini tepe kuvveti, enerji ve başarı durumlarıyla birlikte listeler.
  - FAIL durumundaki satırlar kırmızı, PASS durumundakiler yeşil renkle vurgulanır.
- ⚡ **Grafik - Tablo Etkileşimi (Interactive Highlighting):**
  - Tablodan bir çakma seçildiğinde, grafiklerde o çakmaya ait eğri **kalınlaşır ve kırmızı renkte** ön plana çıkar. Diğer çakma eğrileri arka planda hafif silikleşir. Bu sayede hatalı/anomalili vuruşlar anında tespit edilir.
- 💾 **Raporlama ve Kaydetme:**
  - **Grafikleri Kaydet:** Grafikleri yüksek çözünürlüklü vektörel (SVG) veya piksel (PNG) olarak kaydedebilirsiniz.
  - **Raporu Dışa Aktar:** Analiz özetini ve tüm çakma detaylarını içeren Excel uyumlu bir CSV raporunu tek tıkla kaydedebilirsiniz.
- 📂 **Esnek Veri Okuma:**
  - Hem virgül (`,`) hem de noktalı virgül (`;`) ile ayrılmış dosyaları otomatik olarak tanır ve okur. Bozuk veya eksik verileri filtreleyerek uygulamanın çökmesini engeller.

---

## 📁 Proje Yapısı

```text
PinForceAnalyzer/
│
├── example_data/            # Örnek veri dosyaları
│   └── fake_pin_data.txt    # Örnek pim çakma ham verisi
│
├── grafikler/               # Kaydedilen grafiklerin ve analiz raporlarının dizini
│
├── templates/               # Arayüz kaynakları (Logo, Simge, Font vb.)
│   ├── Logo.png
│   ├── Logo.ico
│   └── Segoe UI.ttf
│
├── .gitignore               # Git dışı bırakılacak dosyalar listesi
├── analyzer.py              # Matematiksel analiz, veri okuma ve çizim çekirdeği
└── main.py                  # Tkinter & PyQt5 GUI arayüzleri ve Safe Launcher
```

---

## 📊 Örnek Veri Formatı

Uygulama, düz metin (.txt) veya CSV dosyalarını okuyabilir. Yorum satırları `#` ile başlar. Satırlar şu formatta olmalıdır:

```csv
# ÇakmaNo,Zaman(ms),Yol(mm),Kuvvet(N)
1,0.00,0.00,42.1
1,0.05,0.50,45.3
1,0.10,1.00,49.2
2,0.00,0.00,41.7
```

---

## 🛠️ Kurulum ve Çalıştırma

### 1. Gereksinimler

Projenin çalışması için bilgisayarınızda **Python 3.8+** kurulu olmalıdır.

#### Sanal Ortam Oluşturma ve Aktifleştirme (Önerilir):
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

#### Gerekli Kütüphanelerin Yüklenmesi:
```bash
pip install numpy matplotlib pillow PyQt5
```
*(Not: `PyQt5` kurulması zorunlu değildir. Kurulu değilse uygulama yerleşik `Tkinter` motoruyla çalışacaktır.)*

### 2. Uygulamayı Başlatma

Uygulamayı başlatmak için ana dizinde şu komutu çalıştırmanız yeterlidir:

```bash
python main.py
```

---

## 🖥️ Kullanım ve Detaylar

### ⚙️ Kalite Limitlerini Güncelleme
Ana ekranın sağ panelinde bulunan limit giriş kutularına analiz etmek istediğiniz sınırları yazıp **Limitleri Uygula** butonuna bastığınızda:
1. Grafikler üzerinde alt/üst limit çizgileri dinamik olarak yeniden çizilir.
2. Sağdaki veri tablosundaki tüm çakmaların **PASS/FAIL** durumları anında güncellenir.
3. Başarı oranı (Yield %) kartı güncel duruma göre yeniden hesaplanır.

### 📋 Hatalı Çakmaları Analiz Etme
Tabloda durum hanesinde **FAIL** yazan (kırmızı renkli) bir çakma satırına tıkladığınızda, sol taraftaki grafiklerde o çakmanın kuvvet-yol ve kuvvet-zaman eğrileri kırmızı renkle kalınlaştırılarak çizilir. Bu özellik, hangi pim çakmasında anormal bir direnç veya yetersiz kuvvet uygulandığını görsel olarak incelemenizi sağlar.

### 💾 Analiz Çıktısı Alma
* **Raporu Kaydet (📊):** Butona tıklayıp raporunuzu kaydederek Excel'de açabilir, istatistiki kalite kontrol (SPC) raporlarınıza ekleyebilirsiniz.
* **Grafiği Kaydet (💾):** Hazırlanan 4'lü matris grafiğini yüksek çözünürlükle sunumlarınız için dışa aktarabilirsiniz.
