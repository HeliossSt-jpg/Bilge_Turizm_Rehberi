import re
import torch


def _build_prompt(sehir: str, ilce: str | None, kategori: str) -> str:
    """
    Seçilen kategoriye (hepsi / gezi / yemek) özel few-shot örnekleri verir.
    Böylece model 'Sadece Gezilecek Yerler' dendiğinde yemek yazmaya kaymaz.
    """
    konum = f"{sehir} ilinin {ilce} ilçesi" if ilce else f"{sehir} şehri"

    if kategori == "gezi":
        ornekler = (
            "Türkiye Gezi Rehberi (Sadece Gezilecek Yerler):\n\n"
            "Konum: Gaziantep ilinin Şahinbey ilçesi\n"
            "Gezilecek Yerler: Gaziantep'in kalbi sayılan Tarihi Bakırcılar Çarşısı'nda "
            "el işçiliği ürünleri inceleyebilir, hemen yakınındaki Gaziantep Kalesi'ne çıkarak "
            "şehri tepeden izleyebilirsin. Ayrıca dünyanın en büyük mozaik müzelerinden biri "
            "olan Zeugma Mozaik Müzesi'ni ve tarihi Antep evlerinin bulunduğu Bey Mahallesi'ni "
            "mutlaka gezi rotana eklemelisin.\n\n"
            "Konum: Mardin ilinin Artuklu ilçesi\n"
            "Gezilecek Yerler: Mezopotamya ovasına bakan tarihi taş sokaklarda yürüyüş yapıp "
            "Zinciriye Medresesi ve Ulu Cami'yi ziyaret edebilirsin. Gün batımını izlemek için "
            "Kasımiye Medresesi mükemmel bir atmosfer sunar. Ayrıca Deyrulzafaran Manastırı ve "
            "Dara Antik Kenti de görülmeye değerdir.\n\n"
        )
        baslangic = f"Konum: {konum}\nGezilecek Yerler:"

    elif kategori == "yemek":
        ornekler = (
            "Türkiye Lezzet Rehberi (Sadece Yöresel Yemekler):\n\n"
            "Konum: Gaziantep ilinin Şahinbey ilçesi\n"
            "Yenilecek Lezzetler: Güne sabah erken saatlerde acılı ve sarımsaklı beyran çorbası "
            "ile başlayabilirsin. Öğle yemeği için odun ateşinde pişen alinazik kebabı veya "
            "küşleme harika bir tercih olur. Tatlı olarak ise bol Antep fıstıklı sıcak katmer "
            "ve fıstıklı baklava yemeden şehirden ayrılmamanı öneririm.\n\n"
            "Konum: Mardin ilinin Artuklu ilçesi\n"
            "Yenilecek Lezzetler: Yöresel mutfakta ağır ateşte pişen kaburga dolması, içli köftenin "
            "Mardin usulü olan ikbebet ve sembusek mutlaka denenmelidir. Yemek sonrası dinlenmek "
            "için tarihi konaklardan birinde dibek kahvesi eşliğinde mola verebilirsin.\n\n"
        )
        baslangic = f"Konum: {konum}\nYenilecek Lezzetler:"

    else:
        ornekler = (
            "Türkiye Kültür, Gezi ve Lezzet Rehberi:\n\n"
            "Konum: Gaziantep ilinin Şahinbey ilçesi\n"
            "Gezilecek Yerler: Tarihi Bakırcılar Çarşısı'nda el işçiliği ürünleri inceleyip "
            "Gaziantep Kalesi'ne çıkarak şehri tepeden izleyebilirsin. Ayrıca Zeugma Mozaik "
            "Müzesi'ni ve Bey Mahallesi'ni mutlaka gezi rotana eklemelisin.\n"
            "Yenilecek Lezzetler: Güne beyran çorbası ile başlayıp öğlen alinazik kebabı veya "
            "küşleme yiyebilirsin. Tatlı olarak bol fıstıklı sıcak katmer ve baklavayı denemelisin.\n\n"
            "Konum: Mardin ilinin Artuklu ilçesi\n"
            "Gezilecek Yerler: Tarihi taş sokaklarda yürüyüş yapıp Zinciriye Medresesi, Ulu Cami "
            "ve Kasımiye Medresesi'ni gezebilir, Dara Antik Kenti'ni görebilirsin.\n"
            "Yenilecek Lezzetler: Ağır ateşte pişen kaburga dolması, ikbebet ve sembusek mutlaka "
            "denenmeli; yemek sonrası dibek kahvesi içilmelidir.\n\n"
        )
        baslangic = f"Konum: {konum}\nGezilecek Yerler:"

    return ornekler + baslangic


def _ciktiyi_temizle(metin: str, kategori: str) -> str:
    # 1. Boş satırlarla ayrılmış paragraflara böl
    paragraflar = [p.strip() for p in re.split(r"\n\s*\n", metin) if p.strip()]
    if not paragraflar:
        return metin.strip()

    # 2. Tek kategoride (gezi veya yemek) sadece ilk paragrafı al
    if kategori in ("gezi", "yemek"):
        temiz = paragraflar[0]
    else:
        # 'hepsi' modunda en fazla 2 paragraf al (Gezilecek Yerler + Yenilecek Lezzetler)
        temiz = "\n\n".join(paragraflar[:2])

    # 3. Eğer son satır yarım kaldıysa veya noktalama ile bitmiyorsa son tam cümlede kes
    son_nokta = max(temiz.rfind("."), temiz.rfind("!"), temiz.rfind("?"))
    if son_nokta != -1 and son_nokta > len(temiz) * 0.4:
        temiz = temiz[: son_nokta + 1]

    return temiz.strip()

def rehber_olustur(
    tokenizer,
    model,
    sehir: str,
    ilce: str | None = None,
    kategori: str = "hepsi",
    min_new_tokens: int = 50,
    max_new_tokens: int = 220,
) -> str:
    prompt = _build_prompt(sehir.strip(), ilce.strip() if ilce else None, kategori)
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    girdi_uzunlugu = inputs["input_ids"].shape[1]

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            min_new_tokens=min_new_tokens,
            max_new_tokens=max_new_tokens,
            do_sample=True,
            temperature=0.55,
            top_p=0.9,
            repetition_penalty=1.18,
            pad_token_id=tokenizer.eos_token_id,
        )

    yeni_tokenler = outputs[0][girdi_uzunlugu:]
    yeni_metin = tokenizer.decode(yeni_tokenler, skip_special_tokens=True)

    baslik = "Yenilecek Lezzetler:" if kategori == "yemek" else "Gezilecek Yerler:"
    return f"{baslik} {_ciktiyi_temizle(yeni_metin, kategori)}"