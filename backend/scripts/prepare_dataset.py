"""Usage: python -m scripts.prepare_dataset data/raw/<file>.json [--out data/processed]"""
import argparse
import json
from pathlib import Path

from app.ai.dataset_prep import prepare

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("path", type=Path)
    ap.add_argument("--out", type=Path, default=Path("data/processed"))
    a = ap.parse_args()
    print(json.dumps(prepare(a.path, a.out), indent=2, ensure_ascii=False))
