"""Time validation of preloaded official samples. Run with uv run python benchmarks/validate_samples.py."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from jsonstat_validator import validate_jsonstat

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--kind", choices=["collection", "dataset", "dimension"], help="sample class"
    )
    args = parser.parse_args()

    samples_dir = Path(__file__).resolve().parents[1] / "tests" / "samples"
    samples = [
        json.loads(path.read_bytes()) for path in sorted(samples_dir.rglob("*.json"))
    ]
    if args.kind:
        samples = [sample for sample in samples if sample["class"] == args.kind]
    if not samples:
        raise SystemExit("No matching JSON-stat samples found.")

    for sample in samples:
        assert validate_jsonstat(sample)

    passes = 600
    start = perf_counter()
    for _ in range(passes):
        for sample in samples:
            validate_jsonstat(sample)
    ms_per_pass = (perf_counter() - start) * 1000 / passes
    print(f"{ms_per_pass:.6f} ms per pass ({len(samples)} samples)")
