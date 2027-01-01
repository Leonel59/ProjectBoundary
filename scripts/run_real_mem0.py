"""CLI to execute the live forensic PBI-001 audit against cloned mem0ai/mem0 v2.2.1."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.adapters.mem0_live import MEM0_CONFIGS, run_real_mem0_audit


def main() -> int:
    mem0_root = ROOT / "external" / "mem0"
    if not mem0_root.exists():
        print(
            f"ERROR: {mem0_root} not found.\n"
            "Clone first: git clone --depth 1 https://github.com/mem0ai/mem0.git external/mem0"
        )
        return 1

    report = run_real_mem0_audit(
        repo_root=ROOT,
        mem0_root=mem0_root,
        results_dir=ROOT / "results",
        eval_per_layer=12,
        bootstrap_resamples=1000,
    )

    t = report["target_tool"]
    inv = report["source_forensic_invariants"]
    print(f"=== {report['audit_id']} ({t['name']} v{t['version']} @ {t['commit_sha'][:12]}) ===")
    print(
        f"Source invariants: ENTITY_PARAMS={inv['entity_params']} | "
        f"entity_store_strips_custom_filters={inv['entity_store_strips_custom_filters_locations']} locations\n"
    )
    for mode, _ in MEM0_CONFIGS:
        d = report["configurations"][mode]
        print(
            f"  {mode:<28} CPLR={d['CPLR']['display']:<22} "
            f"TU={d['TU']['display']:<22} "
            f"S1={d['severity_s1_silent_leaks']:<4} "
            f"S3={d['severity_s3_cross_attr_leaks']}"
        )

    print(
        f"\nForensic reports written to:\n"
        f"  - {ROOT / 'results' / 'real_mem0_report.json'}\n"
        f"  - {ROOT / 'results' / 'real_mem0_report.md'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
