import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
inputs = json.loads((root / "source-inputs.json").read_text(encoding="utf-8"))
expected = inputs["normalized_text_sha256"]
for name, checksum in expected.items():
    data = (root / name).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != checksum:
        raise SystemExit(f"Hash mismatch: {name}")
print(f"Verified {len(expected)} files from {inputs['source_tag']}")
