Fine-tuning guide for this Telegram AI bot

Overview
- This project can be extended by fine-tuning a small language model on your dataset.
- Two workflows are provided:
  1) OpenAI fine-tune (upload JSONL to OpenAI and run fine-tune there) — best if you have an OpenAI key and want hosted fine-tuning.
  2) Hugging Face local fine-tune (using `transformers`) — runs locally (CPU/GPU) and saves a model you can later load.

Files added
- `data/sample_finetune.json` — sample Q/A pairs (prompt/completion).
- `scripts/prepare_openai_jsonl.py` — convert JSON dataset to OpenAI JSONL format.
- `scripts/finetune_hf.py` — script to fine-tune a GPT-2 style model locally.

OpenAI fine-tune (prepare data)
1. Prepare a JSON array of objects with `prompt` and `completion` fields (see `data/sample_finetune.json`).
2. Convert to JSONL:
   ```powershell
   python scripts/prepare_openai_jsonl.py data/sample_finetune.json data/openai_train.jsonl
   ```
3. Upload and create a fine-tune using OpenAI CLI or API (requires an OpenAI account and API key). See OpenAI docs for exact commands.

Hugging Face local fine-tune
1. Install requirements (recommended inside a venv):
   ```powershell
   pip install -r requirements.txt
   pip install transformers datasets accelerate
   ```
2. Fine-tune a small model (example):
   ```powershell
   python scripts/finetune_hf.py --dataset data/sample_finetune.json --model distilgpt2 --output_dir models/fine_tuned_gpt2 --epochs 3 --per_device_train_batch_size 2
   ```
3. After training, load the saved model with `transformers` and generate replies or convert it for serving.

Notes & tips
- For local training a GPU is highly recommended. On CPU training is slow but okay for tiny datasets.
- Start with `distilgpt2` or `gpt2` for experimentation.
- Keep dataset small, clean, and focused to get useful behavior. Use conversational prompt-completion pairs.
- If you want me to integrate a fine-tuned model into the bot (load model and generate replies), I can add that next.
