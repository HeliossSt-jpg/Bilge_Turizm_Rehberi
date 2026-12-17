import os
import torch
from dotenv import load_dotenv
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

load_dotenv()

MODEL_ID = "BILGEM-AI/Bilge-9B-base"


def get_hf_token() -> str:
    token = os.getenv("HF_TOKEN", "").strip()
    if not token or token == "KENDI-TOKENINIZI-GIRINIZ":
        raise ValueError(
            "HATA: Geçerli bir Hugging Face token bulunamadı! "
            "Lütfen .env dosyasına HF_TOKEN değerinizi ekleyin."
        )
    return token


def load_bilge_model():
    token = get_hf_token()
    print(f"[BİLGİ] '{MODEL_ID}' modeli ve tokenizer yükleniyor...")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, token=token)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    if torch.cuda.is_available():
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )

        # Modelin tamamını doğrudan GPU'ya (0. ekran kartı) yüklemeyi dene
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID,
            token=token,
            quantization_config=bnb_config,
            device_map={"": 0},
            use_kernels=False,
        )
        print("[BAŞARILI] Modelin tamamı RTX 5060 GPU üzerinde 4-bit yüklendi!\n")
    else:
        print("[UYARI] CUDA GPU algılanmadı, model CPU üzerinde yükleniyor...")
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID,
            token=token,
            dtype=torch.float32,
            device_map="auto",
            use_kernels=False,
        )

    return tokenizer, model