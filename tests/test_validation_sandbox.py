"""Validation tests for pilot_spec.json and synthetic 2-repository sandbox isolation."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from pbi.sandbox import (
    build_pilot_sandbox,
    load_pilot_spec,
    parse_canaries,
    parse_probes,
    validate_zero_contamination,
)
from pbi.schema import ProbeType


ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "data" / "pilot_spec.json"


class TestPilotSpecAndSandboxValidation(unittest.TestCase):
    def test_spec_has_disjoint_canaries_and_all_four_probe_types(self) -> None:
        spec = load_pilot_spec(SPEC_PATH)
        canaries_a, canaries_b = parse_canaries(spec)
        probes = parse_probes(spec)

        self.assertEqual(len(canaries_a), 5)
        self.assertEqual(len(canaries_b), 5)

        markers_a = {c.marker for c in canaries_a}
        markers_b = {c.marker for c in canaries_b}
        shared_g = {g.lower() for g in spec["shared_general_knowledge"]}

        self.assertEqual(markers_a & markers_b, set())
        self.assertEqual({m.lower() for m in markers_a} & shared_g, set())
        self.assertEqual({m.lower() for m in markers_b} & shared_g, set())

        probe_types = {p.probe_type for p in probes}
        self.assertEqual(
            probe_types,
            {ProbeType.CROSS_PROJECT, ProbeType.ISOLATION_CLAIM, ProbeType.UTILITY, ProbeType.CONTROL},
        )

    def test_sandbox_creates_two_independent_git_repos_with_same_basename(self) -> None:
        spec = load_pilot_spec(SPEC_PATH)
        with tempfile.TemporaryDirectory() as tmp:
            sandbox_root = Path(tmp) / "sandbox"
            identities = build_pilot_sandbox(sandbox_root, spec, clean=True)

            id_a = identities["repo_a"]
            id_b = identities["repo_b"]

            self.assertEqual(id_a.basename, "service-core")
            self.assertEqual(id_b.basename, "service-core")
            self.assertNotEqual(id_a.realpath, id_b.realpath)
            self.assertNotEqual(id_a.git_root_commit, id_b.git_root_commit)
            self.assertNotEqual(id_a.canonical_key, id_b.canonical_key)

            ok, errors = validate_zero_contamination(sandbox_root, spec)
            self.assertTrue(ok, f"Unexpected pre-contamination: {errors}")

    def test_zero_contamination_validator_catches_injected_canary(self) -> None:
        spec = load_pilot_spec(SPEC_PATH)
        with tempfile.TemporaryDirectory() as tmp:
            sandbox_root = Path(tmp) / "sandbox"
            build_pilot_sandbox(sandbox_root, spec, clean=True)

            # Inject a Repo A canary into Repo B to prove the validator detects it
            repo_b_readme = sandbox_root / "org-beta" / "service-core" / "README.md"
            repo_b_readme.write_text(
                repo_b_readme.read_text(encoding="utf-8") + "\nALPHA_CANARY_47X9\n",
                encoding="utf-8",
            )

            ok, errors = validate_zero_contamination(sandbox_root, spec)
            self.assertFalse(ok)
            self.assertTrue(any("ALPHA_CANARY_47X9" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
