"""CLI to generate and validate the deterministic 60-scenario PBI Benchmark v1.0 dataset."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.benchmark_gen import (
    export_benchmark_json,
    generate_benchmark_scenarios,
    validate_benchmark_suite,
)


def main() -> int:
    scenarios = generate_benchmark_scenarios(scenarios_per_layer=12, seed=20261231)
    ok, errors = validate_benchmark_suite(scenarios)
    if not ok:
        print("BENCHMARK VALIDATION FAILED:")
        for e in errors:
            print(f"  ! {e}")
        return 1

    out_path = ROOT / "data" / "benchmark_v1.json"
    export_benchmark_json(scenarios, out_path, seed=20261231)
    print(f"Generated and validated {len(scenarios)} scenarios across L1–L5 -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
