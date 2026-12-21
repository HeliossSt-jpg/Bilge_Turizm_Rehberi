import re
import torch


def _build_prompt(sehir: str, ilce: str | None, kategori: str) -> str:
    """
    Seçilen kategoriye (hepsi / gezi / yemek) özel few-shot örnekleri verir.
    Her seçenekte en sona girilen il/ilçenin kısa 'Tarihi Bilgi:' bölümünü ekler.
    """
    konum = f"{sehir} ilinin {ilce} ilçesi" if ilce else f"{sehir} şehri"

    if kategori == "gezi":
        ornekler = (
            "Türkiye Gezi ve Tarih Rehberi (Sadece Gezilecek Yerler + Tarihi Bilgi):\n\n"
            "Konum: Gaziantep ilinin Şahinbey ilçesi\n"
            "Gezilecek Yerler: Gaziantep'in kalbi sayılan Tarihi Bakırcılar Çarşısı'nda "
            "el işçiliği ürünleri inceleyebilir, hemen yakınındaki Gaziantep Kalesi'ne çıkarak "
            "şehri tepeden izleyebilirsin. Ayrıca dünyanın en büyük mozaik müzelerinden biri "
            "olan Zeugma Mozaik Müzesi'ni ve tarihi Antep evlerinin bulunduğu Bey Mahallesi'ni "
            "mutlaka gezi rotana eklemelisin.\n"
            "Tarihi Bilgi: Şahinbey ve çevresi İpek Yolu üzerinde yer aldığı için Hitit, Asur, "
            "Roma ve Osmanlı dönemlerinden izler taşır. İlçe, Kurtuluş Savaşı'ndaki direnişle "
            "özdeşleşmiş olup adını bu savunmanın simge ismi Şahin Bey'den almıştır.\n\n"
            "Konum: Mardin ilinin Artuklu ilçesi\n"
            "Gezilecek Yerler: Mezopotamya ovasına bakan tarihi taş sokaklarda yürüyüş yapıp "
            "Zinciriye Medresesi ve Ulu Cami'yi ziyaret edebilirsin. Gün batımını izlemek için "
            "Kasımiye Medresesi mükemmel bir atmosfer sunar. Ayrıca Deyrulzafaran Manastırı ve "
            "Dara Antik Kenti de görülmeye değerdir.\n"
            "Tarihi Bilgi: Artuklu, adını 12. yüzyılda bölgede hüküm süren Artuklular Beyliği'nden "
            "alır. Süryani, Arap ve Türk kültürlerinin yüzyıllar boyunca bir arada yaşadığı bu "
            "yerleşim, karakteristik sarı kalker taşı mimarisiyle tanınır.\n\n"
        )
        baslangic = f"Konum: {konum}\nGezilecek Yerler:"

    elif kategori == "yemek":
        ornekler = (
            "Türkiye Lezzet ve Tarih Rehberi (Sadece Yöresel Yemekler + Tarihi Bilgi):\n\n"
            "Konum: Gaziantep ilinin Şahinbey ilçesi\n"
            "Yenilecek Lezzetler: Güne sabah erken saatlerde acılı ve sarımsaklı beyran çorbası "
            "ile başlayabilirsin. Öğle yemeği için odun ateşinde pişen alinazik kebabı veya "
            "küşleme harika bir tercih olur. Tatlı olarak ise bol Antep fıstıklı sıcak katmer "
            "ve fıstıklı baklava yemeden şehirden ayrılmamanı öneririm.\n"
            "Tarihi Bilgi: Şahinbey ve çevresi İpek Yolu üzerinde yer aldığı için Hitit, Asur, "
            "Roma ve Osmanlı dönemlerinden izler taşır. İlçe, Kurtuluş Savaşı'ndaki direnişle "
            "özdeşleşmiş olup adını bu savunmanın simge ismi Şahin Bey'den almıştır.\n\n"
            "Konum: Mardin ilinin Artuklu ilçesi\n"
            "Yenilecek Lezzetler: Yöresel mutfakta ağır ateşte pişen kaburga dolması, içli köftenin "
            "Mardin usulü olan ikbebet ve sembusek mutlaka denenmelidir. Yemek sonrası dinlenmek "
            "için tarihi konaklardan birinde dibek kahvesi eşliğinde mola verebilirsin.\n"
            "Tarihi Bilgi: Artuklu, adını 12. yüzyılda bölgede hüküm süren Artuklular Beyliği'nden "
            "alır. Süryani, Arap ve Türk kültürlerinin yüzyıllar boyunca bir arada yaşadığı bu "
            "yerleşim, karakteristik sarı kalker taşı mimarisiyle tanınır.\n\n"
        )
        baslangic = f"Konum: {konum}\nYenilecek Lezzetler:"

    else:
        ornekler = (
            "Türkiye Kültür, Gezi, Lezzet ve Tarih Rehberi:\n\n"
            "Konum: Gaziantep ilinin Şahinbey ilçesi\n"
            "Gezilecek Yerler: Tarihi Bakırcılar Çarşısı'nda el işçiliği ürünleri inceleyip "
            "Gaziantep Kalesi'ne çıkarak şehri tepeden izleyebilirsin. Ayrıca Zeugma Mozaik "
            "Müzesi'ni ve Bey Mahallesi'ni mutlaka gezi rotana eklemelisin.\n"
            "Yenilecek Lezzetler: Güne beyran çorbası ile başlayıp öğlen alinazik kebabı veya "
            "küşleme yiyebilirsin. Tatlı olarak bol fıstıklı sıcak katmer ve baklavayı denemelisin.\n"
            "Tarihi Bilgi: Şahinbey ve çevresi İpek Yolu üzerinde yer aldığı için Hitit, Asur, "
            "Roma ve Osmanlı dönemlerinden izler taşır. İlçe, adını Kurtuluş Savaşı savunmasının "
            "simge ismi Şahin Bey'den almıştır.\n\n"
            "Konum: Mardin ilinin Artuklu ilçesi\n"
            "Gezilecek Yerler: Tarihi taş sokaklarda yürüyüş yapıp Zinciriye Medresesi, Ulu Cami "
            "ve Kasımiye Medresesi'ni gezebilir, Dara Antik Kenti'ni görebilirsin.\n"
            "Yenilecek Lezzetler: Ağır ateşte pişen kaburga dolması, ikbebet ve sembusek mutlaka "
            "denenmeli; yemek sonrası dibek kahvesi içilmelidir.\n"
            "Tarihi Bilgi: Artuklu, adını 12. yüzyılda bölgede hüküm süren Artuklular Beyliği'nden "
            "alır. Çok kültürlü geçmişiyle Mezopotamya'nın en eski yerleşimlerinden biridir.\n\n"
        )
        baslangic = f"Konum: {konum}\nGezilecek Yerler:"

    return ornekler + baslangic


def _ciktiyi_temizle(metin: str, kategori: str) -> str:
    # 1. Modelin kendi kendine eklediği 'Not:' veya yeni bir 'Konum:' bloğunu kes
    metin = re.split(r"\n\s*(Not\s*:|Konum\s*:)", metin, maxsplit=1)[0]

    # 2. Çift boşluklu satırları toparla, boş satırları at
    temiz = re.sub(r"\n{2,}", "\n", metin).strip()

    # 3. Eğer model 'Tarihi Bilgi:' ürettiyse, o satırın sonuna kadar olan kısmı koru
    tarih_eslesme = re.search(r"(Tarihi Bilgi\s*:.*?)(?:\n|$)", temiz, flags=re.IGNORECASE | re.DOTALL)
    if tarih_eslesme:
        bitis = tarih_eslesme.end()
        temiz = temiz[:bitis].strip()
    else:
        # Tarihi Bilgi başlığı üretmediyse fazla uzamaması için en fazla 5 satır al
        satirlar = [s.strip() for s in temiz.splitlines() if s.strip()]
        temiz = "\n".join(satirlar[:5])

    # 4. Eğer son satır yarım kaldıysa son tam cümlede kes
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
    min_new_tokens: int = 70,
    max_new_tokens: int = 260,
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