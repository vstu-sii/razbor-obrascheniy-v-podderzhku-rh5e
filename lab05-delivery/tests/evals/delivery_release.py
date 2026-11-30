"""Verify locked source inputs and an optional exact immutable release tag."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

PROJECT = Path(__file__).resolve().parents[2]


def check(tag=None):
    snapshot = json.loads(
        (PROJECT / "release/delivery-lab5.json").read_text(encoding="utf-8")
    )
    for name, expected in snapshot["normalized_text_sha256"].items():
        path = (PROJECT / name).resolve()
        if not path.is_relative_to(PROJECT) or not path.is_file():
            raise ValueError("Missing release input: " + name)
        actual = hashlib.sha256(
            path.read_text(encoding="utf-8-sig").encode()
        ).hexdigest()
        if actual != expected:
            raise ValueError("Release input changed: " + name)
    for name in ("requirements.lock", "tests/requirements-lab5.lock"):
        for line in (PROJECT / name).read_text(encoding="utf-8").splitlines():
            if (
                line.strip()
                and not line.lstrip().startswith("#")
                and not re.fullmatch(
                    r"[A-Za-z0-9_.\[\],-]+==[A-Za-z0-9_.+!-]+", line.strip()
                )
            ):
                raise ValueError("Unpinned dependency in " + name)
    if (
        "@sha256:"
        not in (PROJECT / "Dockerfile").read_text(encoding="utf-8").splitlines()[0]
    ):
        raise ValueError("Docker base is not pinned by digest")
    head = subprocess.check_output(
        ["git", "-C", str(PROJECT), "rev-parse", "HEAD"], text=True
    ).strip()
    if tag:
        if not re.fullmatch(r"lab5-release-[a-z0-9.-]+", tag):
            raise ValueError("Invalid release tag")
        target = subprocess.check_output(
            ["git", "-C", str(PROJECT), "rev-parse", tag + "^{commit}"], text=True
        ).strip()
        dirty = subprocess.check_output(
            ["git", "-C", str(PROJECT), "diff", "HEAD", "--", "."], text=True
        )
        if target != head or dirty:
            raise ValueError("Release tag must match clean application HEAD")
    return {
        "source_inputs_verified": len(snapshot["normalized_text_sha256"]),
        "revision": head,
        "tag": tag,
        "exact_tag_verified": bool(tag),
        "models": snapshot["models"],
        "scope": "locked input reproducibility, not bit-identical images or vendor model weights",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-tag")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = check(args.require_tag)
    if args.output:
        if args.output.exists():
            raise ValueError("Use a new output file")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))
