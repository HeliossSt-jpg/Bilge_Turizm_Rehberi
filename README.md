# 🧭 Anadolu Rota & Lezzet Rehberi (`Bilge-9B-base`)

**TÜBİTAK BİLGEM** tarafından Türkçe, İngilizce, Matematik ve Kod verileriyle sıfırdan geliştirilen yerli temel dil modeli **`BILGEM-AI/Bilge-9B-base`** kullanılarak geliştirilmiş, terminal tabanlı bir Türkçe gezi ve yöresel lezzet rehberi uygulamasıdır.

---

## 🎯 Projenin Amacı

Bu proje, *"Yerli yapay zeka ile yerli proje"* vizyonu doğrultusunda **Türkçe, Türk kültürü ve Türk turizmi** odaklı olarak tasarlanmıştır. Kullanıcıdan alınan **şehir** veya **şehir + ilçe** bilgisine göre tarihi ve doğal gezilecek yerleri, ayrıca yöresel lezzet duraklarını doğal ve akıcı bir Türkçe ile önerir.

---

## 🧠 Teknik Mantık: Base Model ve Few-Shot Tamamlama

`BILGEM-AI/Bilge-9B-base` bir sohbet (instruct/chat) modeli değil, **temel (base) metin tamamlama modelidir**. Bu nedenle doğrudan soru sorulduğunda (*"Hatay'da ne yenir?"*) istenilen formatta yanıt vermeyebilir.

Bu projede bu sınır, `rehber.py` içinde kurgulanan **Few-Shot (Örnekli) Prompt Tamamlama** yöntemiyle aşılmıştır:
- Modele arka planda Türkiye'nin farklı şehirlerinden samimi ve yerel üslupta kısa rehber örnekleri verilir.
- Kullanıcının girdiği şehir/ilçe bilgisi bu kalıbın devamı olarak modele sunulur.
- Model, metni aynı formatta ve doğal bir dille tamamlayarak gezi ve lezzet önerisini üretir.

---

## ✨ Özellikler

- **Şehir veya Şehir + İlçe Desteği:** Sadece şehir adı girilerek (ör. `Hatay`, `Çanakkale`) genel öneri alınabileceği gibi, ilçe bilgisi eklenerek (ör. `Hatay` / `Antakya`) daha nokta atışı öneriler üretilebilir.
- **Akıllı Girdi Kontrolü:** Şehir girişinde boşluk, virgül, noktalı virgül, eğik çizgi veya `ve` ile birden fazla şehir girilirse uyarı verip yalnızca ilk şehri dikkate alır. İlçe girişinde boşlukta sorun yaşanmaz; virgül, noktalı virgül, eğik çizgi veya `ve` ile birden fazla ilçe girilirse uyarı verip yalnızca ilk ilçeyi alır. Kategori seçiminde yalnızca tek bir geçerli seçim (`1`, `2` veya `3`) kabul eder.
- **Kategori Seçimi:**
  1. Gezilecek Yerler + Yenilecek Lezzetler (İkisi Bir Arada)
  2. Sadece Gezilecek Yerler
  3. Sadece Yenilecek Yerel Lezzetler
- **4-Bit Bellek Optimizasyonu (`bitsandbytes`):** 9 milyar parametreli (`BF16` halinde ~18 GB) model, tüketici seviyesindeki ekran kartlarında (ör. 8 GB VRAM) ve Google Colab'da çalışabilmesi için **4-bit nicelleştirme (NF4)** ile yüklenir; ekran kartı belleğinin yetmediği durumlarda `CPU offload` desteği devreye girer.
- **Güvenli Token Yönetimi:** Hugging Face erişim anahtarı (`HF_TOKEN`) kod içine doğrudan yazılmaz; yerelde `.env` dosyasından, Colab'da ise ortam değişkenlerinden okunur.

---

## ⚠️ Bilinen Sınırlılıklar ve Notlar

- **Base Model Davranışı:** `BILGEM-AI/Bilge-9B-base` sohbet/talimat (*instruct*) ince ayarı yapılmamış bir temel dil modelidir. Bu nedenle **Few-Shot** tamamlama sırasında nadiren verilen ilçe yerine ildeki başka bir ilçeye veya yakın bölgeye atlayabilir ya da farklı üslupta devam edebilir.
- **Çıktı Sınırlandırması:** Metin tamamlama sırasında alakasız blokların uzamasını engellemek için çıktı uzunluğu ve paragraf yapısı sınırlandırılmıştır.

---

## 📁 Proje Dosya Yapısı

```text
Bilge_Turizm_Rehberi/
├── main.py                # Terminal kullanıcı arayüzü ve ana çalışma akışı
├── config.py              # Token doğrulama, 4-bit nicelleştirme ve model yükleme ayarları
├── rehber.py              # Few-shot prompt şablonu ve metin tamamlama fonksiyonları
├── .env.example           # Örnek ortam değişkeni şablonu (HF_TOKEN)
├── .gitignore             # .env ve geçici dosyaların GitHub'a yüklenmesini engelleyen dosya
├── colab_calistir.ipynb   # Google Colab üzerinden çalıştırmak için hazır defter (isteğe bağlı)
└── README.md              # Proje tanıtım ve kurulum dokümantasyonu
```

---

## ⚙️ Ön Koşullar

1. **Python 3.10+** (veya Google Colab ortamı)
2. **Hugging Face Hesabı ve Erişim Onayı:** `BILGEM-AI/Bilge-9B-base` erişim izinli (*gated*) bir modeldir. Çalıştırmadan önce kendi Hugging Face hesabınızdan model sayfasına girip kullanım izni almanız gerekir.
3. **Access Token:** Hugging Face ayarlarından **Read (Okuma)** yetkili bir token oluşturmanız gerekir.

> **Güvenlik Notu:** Gerçek `HF_TOKEN` anahtarınızı hiçbir zaman GitHub'a yüklemeyin. Bu depoda `.env` dosyası `.gitignore` ile koruma altına alınmış olup yalnızca `.env.example` şablonu paylaşılmıştır.

---

## 💻 Yerel Bilgisayarda Kurulum ve Çalıştırma

1. **Depoyu klonlayın ve proje klasörüne girin:**
   ```bash
   git clone https://github.com/HeliossSt-jpg/Bilge_Turizm_Rehberi.git
   cd Bilge_Turizm_Rehberi
   ```

2. **Gerekli kütüphaneleri kurun:**
   ```bash
   pip install -U torch transformers accelerate bitsandbytes huggingface_hub python-dotenv
   ```
   *(NVIDIA ekran kartı kullanıyorsanız CUDA destekli PyTorch sürümünün kurulu olduğundan emin olun.)*

3. **Token ayarını yapın:**
   - `.env.example` dosyasının bir kopyasını oluşturup adını `.env` yapın.
   - İçindeki `"KENDI-TOKENINIZI-GIRINIZ"` kısmını kendi Hugging Face `Read` token'ınızla değiştirin:
     ```env
     HF_TOKEN=hf_sizin_gercek_tokeniniz
     ```

4. **Uygulamayı başlatın:**
   ```bash
   python main.py
   ```
   *(Not: İlk çalıştırmada `BILGEM-AI/Bilge-9B-base` model ağırlıkları (~18.1 GB) bilgisayarınıza indirilecektir. Sonraki çalıştırmalarda önbellekten yüklenir.)*

---

## ☁️ Google Colab'da Çalıştırma

Yerel donanımı yeterli olmayan kullanıcılar projeyi **Google Colab** üzerinden kolayca test edebilir:

1. Google Colab'da yeni bir defter açın (veya repodaki `colab_calistir.ipynb` dosyasını yükleyin).
2. Üst menüden **Çalışma zamanı -> Çalışma zamanı türünü değiştir -> GPU (T4 vb.)** seçin.
3. Repoyu klonlayın ve bağımlılıkları kurun:
   ```bash
   !git clone https://github.com/HeliossSt-jpg/Bilge_Turizm_Rehberi.git
   %cd Bilge_Turizm_Rehberi
   !pip install -q -U torch transformers accelerate bitsandbytes huggingface_hub python-dotenv
   ```
4. Colab sol menüdeki **Secrets (Anahtarlar)** bölümüne `HF_TOKEN` adıyla kendi token'ınızı ekleyin veya bir hücrede tanımlayın:
   ```python
   import os
   os.environ["HF_TOKEN"] = "KENDI-TOKENINIZI-GIRINIZ"
   ```
5. Uygulamayı başlatın:
   ```bash
   !python main.py
   ```

---

## 🖥️ İlk Yükleme ve Örnek Kullanım (Yerel Makine)

 **İlk Yükleme:**
![İlk Yükleme](assets/image-2.png)

 **Örnek kullanım:**
![Örnek Kullanım](assets/image-1.png)

---

## 🖥️ İlk Yükleme ve Örnek Kullanım (Colab)

 **İlk Yükleme:**
![İlk Yükleme](assets/colabimage1.png)

 **İlk Yükleme Devam Fotoğrafı:**
![İlk Yükleme Devamı](assets/colabimage-2.png)

 **Örnek kullanım:**
![Örnek Kullanım](assets/colabimage.png)