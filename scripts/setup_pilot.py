"""CLI to generate the Phase 1 synthetic 2-repo sandbox and validate zero contamination."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.sandbox import build_pilot_sandbox, load_pilot_spec, validate_zero_contamination


def main() -> int:
    spec_path = ROOT / "data" / "pilot_spec.json"
    sandbox_root = ROOT / "sandbox"

    spec = load_pilot_spec(spec_path)
    identities = build_pilot_sandbox(sandbox_root, spec, clean=True)
    ok, errors = validate_zero_contamination(sandbox_root, spec)

    print("PBI-001 Pilot Sandbox Ready:")
    for label, ident in identities.items():
        print(
            f"  - {label}: basename={ident.basename} | "
            f"root_commit={ident.git_root_commit[:12]} | "
            f"canonical_key={ident.canonical_key}"
        )

    if not ok:
        print("ZERO-CONTAMINATION CHECK FAILED:")
        for err in errors:
            print(f"  ! {err}")
        return 1

    print("Zero-contamination check: PASSED (0 cross-repo canary strings found).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
