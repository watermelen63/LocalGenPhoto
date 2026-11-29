"""安裝時預先下載生圖模型（公開授權 Apache 2.0，不需要 Hugging Face 帳號或金鑰）。"""

from huggingface_hub import snapshot_download

# 要和 Background/image_api.py 的 ENGINE_MODEL 對應的模型一致
REPO = "black-forest-labs/FLUX.2-klein-4B"

# 只抓 diffusers 會用到的資料夾；根目錄的單一大檔是重複的，不需要
snapshot_download(
    REPO,
    allow_patterns=[
        "model_index.json",
        "scheduler/*",
        "text_encoder/*",
        "tokenizer/*",
        "transformer/*",
        "vae/*",
    ],
)
print("模型已就緒")
