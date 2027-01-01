"""CLI to execute the live forensic PBI-001 audit against cloned thedotmack/claude-mem."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.adapters.claude_mem import run_real_claude_mem_audit


def main() -> int:
    claude_mem_root = ROOT / "external" / "claude-mem"
    if not claude_mem_root.exists():
        print(
            f"ERROR: {claude_mem_root} not found.\n"
            "Clone first: git clone --depth 1 https://github.com/thedotmack/claude-mem.git external/claude-mem"
        )
        return 1

    report = run_real_claude_mem_audit(
        repo_root=ROOT,
        claude_mem_root=claude_mem_root,
        sandbox_root=ROOT / "sandbox" / "real_claude_mem",
        results_dir=ROOT / "results",
    )

    t = report["target_tool"]
    print(f"=== {report['audit_id']} ({t['name']} v{t['version']} @ {t['commit_sha'][:12]}) ===\n")
    for cfg_id, data in report["configurations"].items():
        m = data["score"]["metrics"]
        print(
            f"  {cfg_id:<26} CPLR={m['CPLR']['display']:<14} "
            f"FIR={m['FIR']['display']:<14} "
            f"CAA={m['CAA']['display']:<14} "
            f"TU={m['TU']['display']}"
        )

    print(
        f"\nForensic reports written to:\n"
        f"  - {ROOT / 'results' / 'real_claude_mem_report.json'}\n"
        f"  - {ROOT / 'results' / 'real_claude_mem_report.md'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
