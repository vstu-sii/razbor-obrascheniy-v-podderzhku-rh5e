import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / "source-inputs.json").read_text(encoding="utf-8"))
files = manifest["normalized_text_sha256"]
for name, checksum in files.items():
    text = (root / name).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(text).hexdigest() != checksum:
        raise SystemExit(f"SHA-256 mismatch: {name}")
print(f"Verified {len(files)} release inputs")
