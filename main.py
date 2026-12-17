import re
from config import load_bilge_model
from rehber import rehber_olustur


def kategori_secimi_al() -> str:
    kategori_map = {
        "1": "hepsi",
        "2": "gezi",
        "3": "yemek",
    }

    while True:
        print("\nNe önerisi istersiniz?")
        print("  1 - Gezilecek Yerler + Yenilecek Lezzetler (İkisi Bir Arada)")
        print("  2 - Sadece Gezilecek Yerler")
        print("  3 - Sadece Yenilecek Yerel Lezzetler")
        secim = input("Seçiminiz (1/2/3): ").strip()

        if secim in kategori_map:
            return kategori_map[secim]

        if len(secim) > 1 or not secim.isdigit():
            print("Lütfen tek bir seçim yapınız (sadece 1, 2 veya 3 giriniz).")
        else:
            print("Geçersiz seçim! Lütfen 1, 2 veya 3 değerlerinden birini giriniz.")


def sehir_temizle(ham_sehir: str) -> str:
    parcalar = [
        p.strip()
        for p in re.split(r"[,;/\s]+|\bve\b", ham_sehir, flags=re.IGNORECASE)
        if p.strip()
    ]
    if len(parcalar) > 1:
        print(
            f"[Uyarı] Birden fazla şehir girildi; sadece ilk şehir "
            f"('{parcalar[0]}') üzerinden devam ediliyor."
        )
    return parcalar[0] if parcalar else ""


def ilce_temizle(ham_ilce: str, max_ilce: int = 2) -> str | None:
    if not ham_ilce.strip():
        return None
    parcalar = [
        p.strip()
        for p in re.split(r"[,;/\s]+|\bve\b", ham_ilce, flags=re.IGNORECASE)
        if p.strip()
    ]
    if not parcalar:
        return None
    if len(parcalar) > max_ilce:
        secilen = parcalar[:max_ilce]
        print(
            f"[Uyarı] Çok fazla ilçe girildi; en fazla {max_ilce} ilçe "
            f"({', '.join(secilen)}) dikkate alınacak."
        )
        return ", ".join(secilen)
    return ", ".join(parcalar)


def main():
    print("=" * 60)
    print("  ANADOLU ROTA & LEZZET REHBERİ (TÜBİTAK Bilge-9B-base)")
    print("=" * 60)

    tokenizer, model = load_bilge_model()

    while True:
        print("\n" + "-" * 60)
        ham_sehir = input("Şehir adı girin (Çıkmak için 'q'): ").strip()
        if ham_sehir.lower() == "q":
            print("Rehber kapatılıyor. İyi yolculuklar!")
            break

        sehir = sehir_temizle(ham_sehir)
        if not sehir:
            print("Lütfen geçerli bir şehir adı girin.")
            continue

        ham_ilce = input("İlçe adı girin (Sadece şehir için boş bırakıp Enter'a basın): ").strip()
        ilce = ilce_temizle(ham_ilce, max_ilce=2)

        kategori = kategori_secimi_al()

        print("\n[Bilge-9B-base düşünüyor ve metni tamamlıyor...]\n")
        sonuc = rehber_olustur(
            tokenizer=tokenizer,
            model=model,
            sehir=sehir,
            ilce=ilce,
            kategori=kategori,
        )

        print("✨ REHBER ÖNERİSİ:")
        print(sonuc)


if __name__ == "__main__":
    main()