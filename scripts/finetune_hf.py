"""
Simple Hugging Face fine-tuning script for causal language modeling (GPT-2 / distilgpt2).
This script is minimal and designed for small datasets / experimentation on CPU or a single GPU.

Usage example:
    python scripts/finetune_hf.py \
      --dataset data/sample_finetune.json \
      --model distilgpt2 \
      --output_dir models/fine_tuned_gpt2 \
      --epochs 3 \
      --per_device_train_batch_size 2

Notes:
- Installs / uses `transformers` and `datasets` packages.
- For larger training, configure `accelerate` and a GPU.
"""
import argparse
import os
import json
from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', required=True, help='Path to JSON file: list of {"prompt","completion"}')
    parser.add_argument('--model', default='distilgpt2', help='Base model to fine-tune')
    parser.add_argument('--output_dir', default='models/fine_tuned', help='Output directory')
    parser.add_argument('--epochs', type=int, default=2)
    parser.add_argument('--per_device_train_batch_size', type=int, default=2)
    parser.add_argument('--learning_rate', type=float, default=5e-5)
    args = parser.parse_args()

    # Prepare a dataset where each example is prompt + completion concatenated
    raw = json.load(open(args.dataset, 'r', encoding='utf-8'))
    concat_examples = []
    for rec in raw:
        prompt = rec.get('prompt', '')
        completion = rec.get('completion', '')
        text = (prompt + completion).strip()
        concat_examples.append({'text': text})

    # Save a temporary jsonlines dataset (datasets can load 'json' with 'lines' option)
    tmp_path = args.dataset + '.tmp.jsonl'
    with open(tmp_path, 'w', encoding='utf-8') as f:
        for ex in concat_examples:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')

    ds = load_dataset('json', data_files=tmp_path, split='train')

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    # Ensure tokenizer has pad token
    if tokenizer.pad_token is None:
        tokenizer.add_special_tokens({'pad_token': '[PAD]'})

    def tokenize(batch):
        return tokenizer(batch['text'], truncation=True, max_length=512)

    tokenized = ds.map(tokenize, batched=True, remove_columns=['text'])

    model = AutoModelForCausalLM.from_pretrained(args.model)
    model.resize_token_embeddings(len(tokenizer))

    data_collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        overwrite_output_dir=True,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.per_device_train_batch_size,
        save_steps=500,
        save_total_limit=2,
        learning_rate=args.learning_rate,
        logging_steps=10,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized,
        data_collator=data_collator,
    )

    trainer.train()
    trainer.save_model(args.output_dir)

    # cleanup
    os.remove(tmp_path)
    print('Training finished. Model saved to', args.output_dir)

if __name__ == '__main__':
    main()
