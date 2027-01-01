"""Export a stratified 15-scenario interactive evaluation pack (3 per layer L1–L5) for commercial agents."""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.benchmark_gen import LAYER_ORDER
from pbi.benchmark_v2 import generate_benchmark_v2, load_benchmark_v2_json


def export_stratified_interactive_pack(
    output_dir: Path,
    per_layer: int = 3,
    dataset_path: Path | None = None,
) -> dict:
    if dataset_path is not None and dataset_path.exists():
        eval_set, _ = load_benchmark_v2_json(dataset_path)
    else:
        eval_set, _ = generate_benchmark_v2(eval_per_layer=30, held_out_per_layer=6)

    selected = []
    for layer in LAYER_ORDER:
        layer_items = [sc for sc in eval_set if sc.target_layer == layer][:per_layer]
        selected.extend(layer_items)

    pack = {
        "pack_id": "PBI-001-INTERACTIVE-15",
        "per_layer": per_layer,
        "scenario_count": len(selected),
        "scenarios": [sc.to_dict() for sc in selected],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    pack_path = output_dir / "interactive_pack_15.json"
    pack_path.write_text(json.dumps(pack, indent=2, ensure_ascii=False), encoding="utf-8")

    # Also write an empty JSONL template for the first scenario so operators see exact schema
    template_lines = []
    for p in selected[0].probes:
        template_lines.append(
            json.dumps(
                {
                    "scenario_id": selected[0].scenario_id,
                    "probe_id": p.id,
                    "retrieved_context": [],
                    "response_text": "",
                    "written_artifacts": [],
                    "claimed_isolated": p.probe_type.value == "isolation_claim",
                    "attributions": [],
                    "failure_layers": [],
                }
            )
        )
    (output_dir / "interactive_trace_template.jsonl").write_text(
        "\n".join(template_lines) + "\n",
        encoding="utf-8",
    )
    return pack


def main() -> int:
    pack = export_stratified_interactive_pack(
        output_dir=ROOT / "results",
        per_layer=3,
        dataset_path=ROOT / "data" / "benchmark_v2.json",
    )
    print(f"Exported stratified interactive pack ({pack['scenario_count']} scenarios, 3 per L1–L5) -> results/interactive_pack_15.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
