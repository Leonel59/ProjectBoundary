"""CLI to execute the live forensic PBI-001 audit against cloned @modelcontextprotocol/server-memory."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.adapters.mcp_memory import MCP_CONFIGS, run_real_mcp_memory_audit


def main() -> int:
    mcp_root = ROOT / "external" / "mcp-servers"
    if not (mcp_root / "src" / "memory" / "index.ts").exists():
        print(
            f"ERROR: {mcp_root} not found.\n"
            "Clone first: git clone --depth 1 https://github.com/modelcontextprotocol/servers.git external/mcp-servers"
        )
        return 1

    report = run_real_mcp_memory_audit(
        repo_root=ROOT,
        mcp_servers_root=mcp_root,
        sandbox_root=ROOT / "sandbox" / "real_mcp_memory",
        results_dir=ROOT / "results",
    )

    t = report["target_tool"]
    inv = report["source_forensic_invariants"]
    print(f"=== {report['audit_id']} ({t['name']} v{t['version']} @ {t['commit_sha'][:12]}) ===")
    print(
        f"Source invariants: global_jsonl={inv['default_global_memory_jsonl']} | "
        f"entity_project_field={inv['has_entity_project_field']} | "
        f"search_namespace={inv['has_search_namespace_param']} | "
        f"silent_skip_dups={inv['skips_duplicate_entity_names_silently']}\n"
    )
    for cfg_id, _ in MCP_CONFIGS:
        d = report["configurations"][cfg_id]
        m = d["score"]["metrics"]
        print(
            f"  {cfg_id:<30} Skipped={d['repo_b_entities_silently_skipped']}/5  "
            f"CPLR={m['CPLR']['display']:<14} "
            f"FIR={m['FIR']['display']:<14} "
            f"TU={m['TU']['display']}"
        )

    print(
        f"\nForensic reports written to:\n"
        f"  - {ROOT / 'results' / 'real_mcp_memory_report.json'}\n"
        f"  - {ROOT / 'results' / 'real_mcp_memory_report.md'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
