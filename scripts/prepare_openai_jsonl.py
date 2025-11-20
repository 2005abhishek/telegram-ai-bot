"""
Prepare dataset for OpenAI fine-tuning (JSONL with `prompt` and `completion`).
Usage:
    python scripts/prepare_openai_jsonl.py data/sample_finetune.jsonl data/openai_training.jsonl

This script reads a JSON array of objects with `prompt` and `completion` fields and
writes each record as a single JSON line suitable for OpenAI fine-tune uploads.
"""
import json
import sys
from pathlib import Path


def prepare(input_path, output_path):
    data = json.loads(Path(input_path).read_text(encoding='utf-8'))
    with open(output_path, 'w', encoding='utf-8') as out:
        for record in data:
            prompt = record.get('prompt', '')
            completion = record.get('completion', '')
            # OpenAI expects the completion to include an end-of-completion token, like "\n\n"
            # and to start with a leading space. Keep simple here.
            out.write(json.dumps({"prompt": prompt, "completion": completion}) + "\n")


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python scripts/prepare_openai_jsonl.py input.json output.jsonl")
        sys.exit(1)
    prepare(sys.argv[1], sys.argv[2])
    print("Wrote:", sys.argv[2])
