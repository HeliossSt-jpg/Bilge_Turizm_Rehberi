import re
from config import load_bilge_model
from rehber import rehber_olustur

KATEGORI_HARITASI = {
    "1": ("hepsi", "Gezilecek Yerler + Yenilecek Lezzetler (İkisi Bir Arada)"),
    "2": ("gezi", "Sadece Gezilecek Yerler"),
    "3": ("yemek", "Sadece Yenilecek Yerel Lezzetler"),
}


def sehir_al_ve_temizle() -> str:
    """Şehir girdisini alır; birden fazla şehir girilirse uyarır ve ilkini seçer."""
    while True:
        ham = input("\nŞehir adı girin (Çıkmak için 'q'): ").strip()
        if not ham:
            print("[Uyarı] Lütfen en az bir şehir adı girin.")
            continue

        if ham.lower() == "q":
            return "q"

        parcalar = [
            p.strip()
            for p in re.split(r"[,;/\s]+|\bve\b", ham, flags=re.IGNORECASE)
            if p.strip()
        ]
        if len(parcalar) > 1:
            secilen = parcalar[0]
            print(f"[Uyarı] Birden fazla şehir girildi; yalnızca ilk şehir ('{secilen}') dikkate alınacak.")
            return secilen

        return parcalar[0]


def ilce_al_ve_temizle() -> str | None:
    """İlçe girdisini alır; boşsa None döner, birden fazla girilirse uyarır ve ilkini alır."""
    ham = input("İlçe adı girin (Sadece şehir için boş bırakıp Enter'a basın): ").strip()
    if not ham:
        return None

    parcalar = [
        p.strip()
        for p in re.split(r"[,;/]|\bve\b", ham, flags=re.IGNORECASE)
        if p.strip()
    ]
    if len(parcalar) > 1:
        secilen = parcalar[0]
        print(f"[Uyarı] Birden fazla ilçe girildi; yalnızca ilk ilçe ('{secilen}') dikkate alınacak.")
        return secilen

    return parcalar[0]


def kategori_al() -> str:
    """Kullanıcıdan 1/2/3 alır ve rehber_olustur() için 'hepsi'/'gezi'/'yemek' döndürür."""
    print("\nNe önerisi istersiniz?")
    for kod, (_, aciklama) in KATEGORI_HARITASI.items():
        print(f"  {kod} - {aciklama}")

    while True:
        secim = input("Seçiminiz (1/2/3): ").strip()
        if secim in KATEGORI_HARITASI:
            return KATEGORI_HARITASI[secim][0]
        print("[Uyarı] Geçersiz seçim. Lütfen yalnızca 1, 2 veya 3 girin.")


def main() -> None:
    print("=" * 60)
    print("  ANADOLU ROTA & LEZZET REHBERİ (TÜBİTAK Bilge-9B-base)")
    print("=" * 60)

    tokenizer, model = load_bilge_model()

    while True:
        sehir = sehir_al_ve_temizle()
        if sehir == "q":
            print("Görüşmek üzere!")
            break

        ilce = ilce_al_ve_temizle()
        kategori = kategori_al()

        print("\n[Bilge-9B-base düşünüyor ve metni tamamlıyor...]")
        try:
            cikti = rehber_olustur(
                tokenizer=tokenizer,
                model=model,
                sehir=sehir,
                ilce=ilce,
                kategori=kategori,
            )
            print("\n✨ REHBER ÖNERİSİ:")
            print(cikti)
        except Exception as exc:
            print(f"\n[Hata] Öneri üretilirken bir sorun oluştu: {exc}")

        print("-" * 60)


if __name__ == "__main__":
    main()