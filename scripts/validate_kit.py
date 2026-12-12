#!/usr/bin/env python3
"""Validate build-kit structure; never claim that the CounterCheck app is built."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_json(path: Path) -> object:
    def reject_constant(value: str) -> None:
        raise ValueError(f"Non-finite JSON constant {value} in {path}")

    return json.loads(path.read_text(encoding="utf-8"), parse_constant=reject_constant)


def check_structure() -> None:
    required = [
        "README.md", "AGENTS.md", "MASTER_PROMPT.md", "PLANS.md", "PROJECT_STATUS.md",
        "DECISIONS.md", "KIT_VALIDATION.md", "START_HERE.md", "IMPLEMENTATION_LOG.md",
        "EXPERIMENT_LOG.md", "OFFLINE_READINESS.md", "pyproject.toml", ".python-version",
        "docs/11_NOVELTY_PROTOCOL.md", "docs/12_OFFLINE_DEMO_PROTOCOL.md",
        "docs/NOVELTY_AND_ABLATIONS.md", "prompts/08_NOVELTY.md", "prompts/09_OFFLINE_DEMO.md",
        "sources/abstract.pdf", "sources/organizer_brief.pdf", "sources/manifest.json",
        "sources/SOURCE_NOTES.md", "scripts/doctor.py", "scripts/verify_fixture_math.py",
        "schemas/run-result.schema.json", "schemas/feedback-metadata.schema.json",
        "fixtures/hand_calculated_ope.json", "fixtures/simpson_expected.json",
        "fixtures/sensitivity_expected.json", "compat/requirements-obp.txt",
    ]
    for relative in required:
        path = ROOT / relative
        require(path.is_file() and path.stat().st_size > 0, f"Missing/empty: {relative}")
    require(len(list((ROOT / "docs").glob("[0-9][0-9]_*.md"))) >= 12,
            "Expected the twelve numbered specification documents")
    require(len(list((ROOT / "prompts").glob("*.md"))) >= 12,
            "Expected the twelve phase/recovery prompts")
    require(len(list((ROOT / "configs").glob("*.yaml"))) >= 10,
            "Expected at least the ten original scenario/study configurations")
    print("PASS required files and specification/prompt/configuration counts")


def check_sources() -> None:
    manifest = read_json(ROOT / "sources/manifest.json")
    for record in manifest["files"]:
        path = ROOT / "sources" / record["file"]
        require(path.stat().st_size == record["bytes"], f"Source size mismatch: {path.name}")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"],
                f"Source hash mismatch: {path.name}")
    print("PASS original PDF source hashes and sizes")


def check_text_and_python() -> None:
    link_pattern = re.compile(r"\[[^\]\n]+\]\(([^)\n]+)\)")
    for path in sorted(ROOT.rglob("*.md")):
        if "artifacts" in path.relative_to(ROOT).parts or any(part.startswith(".venv") for part in path.parts):
            continue
        content = path.read_text(encoding="utf-8")
        fences = re.findall(r"^\s*```", content, flags=re.MULTILINE)
        require(len(fences) % 2 == 0, f"Unbalanced code fences: {path.relative_to(ROOT)}")
        link_text = re.sub(r"```.*?```", "", content, flags=re.DOTALL)
        link_text = re.sub(r"\\\[.*?\\\]", "", link_text, flags=re.DOTALL)
        link_text = re.sub(r"`[^`]*`", "", link_text)
        for target in link_pattern.findall(link_text):
            target = target.strip().split(' "', 1)[0].strip("<>")
            parsed = urlparse(target)
            if parsed.scheme or not parsed.path:
                continue
            resolved = (path.parent / unquote(parsed.path)).resolve()
            require(resolved.exists(), f"Broken local link in {path.relative_to(ROOT)}: {target}")
    for path in sorted((ROOT / "scripts").glob("*.py")):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for path in sorted((ROOT / "src").rglob("*.py")):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    root_agent_bytes = (ROOT / "AGENTS.md").stat().st_size
    for nested in [ROOT / "src/countercheck/AGENTS.md", ROOT / "app/AGENTS.md", ROOT / "tests/AGENTS.md"]:
        require(root_agent_bytes + nested.stat().st_size < 32768,
                "Bundled root and nested instructions exceed 32 KiB (global files are external)")
    print("PASS local Markdown links, code fences, Python syntax, and bundled instruction size")


def check_structured_files(strict: bool) -> None:
    for directory in ("schemas", "fixtures", "sources"):
        for path in sorted((ROOT / directory).glob("*.json")):
            read_json(path)
    print("PASS finite, parseable JSON contracts/fixtures/manifests")
    try:
        import tomllib
    except ImportError:
        if strict:
            raise RuntimeError("Strict kit validation needs Python 3.11+ for tomllib") from None
        print("SKIP TOML parsing: use Python 3.12 or the strict check after setup")
    else:
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        require(project["project"]["requires-python"] == ">=3.12,<3.13", "Core Python contract changed")
        require("obp" not in " ".join(project["project"]["dependencies"]).lower(),
                "Legacy OBP must not enter the core dependencies")
        print("PASS TOML syntax and isolated core dependency declaration")
    try:
        import yaml
    except ImportError:
        if strict:
            raise RuntimeError("Strict kit validation needs PyYAML") from None
        print("SKIP YAML parsing: PyYAML becomes available after application setup")
    else:
        for path in sorted((ROOT / "configs").glob("*.yaml")):
            config = yaml.safe_load(path.read_text(encoding="utf-8"))
            require(config["schema_version"] == "1.0", f"Invalid config version: {path.name}")
            require(config["estimation"]["primary"] == "dr", f"Primary method changed: {path.name}")
            for target in config.get("benchmark", {}).get("scenario_files", []):
                require((ROOT / target).is_file(), f"Unknown scenario file: {target}")
            simulation = config.get("simulation")
            if simulation:
                for row in simulation["q_base"]:
                    for probability in row:
                        require(0 < probability * simulation["reward_scale"] < 1,
                                f"Invalid base reward probability: {path.name}")
                require(0 < simulation["logger_action1_probability"] < 1,
                        f"Invalid logger probability: {path.name}")
            grid = config["sensitivity"]["lambda_grid"]
            require(grid[0] == 1 and grid == sorted(set(grid)), f"Invalid Lambda grid: {path.name}")
        print("PASS YAML syntax, referenced scenarios, primary method, and basic numerical settings")
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        if strict:
            raise RuntimeError("Strict kit validation needs jsonschema") from None
        print("SKIP JSON Schema meta-validation: install dev dependencies for the strict check")
    else:
        for path in sorted((ROOT / "schemas").glob("*.schema.json")):
            Draft202012Validator.check_schema(read_json(path))
        print("PASS JSON Schema Draft 2020-12 meta-validation")


def check_release_manifest() -> None:
    manifest_path = ROOT / "MANIFEST.json"
    require(manifest_path.is_file(), "Release manifest missing")
    manifest = read_json(manifest_path)
    for record in manifest["files"]:
        path = ROOT / record["path"]
        require(path.is_file(), f"Release file missing: {record['path']}")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"],
                f"Release bytes changed: {record['path']} (expected after intentional local edits)")
    print(f"PASS original release hashes for {len(manifest['files'])} files")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Require YAML/TOML/schema validation")
    parser.add_argument("--verify-release", action="store_true", help="Check original delivered file hashes")
    args = parser.parse_args()
    try:
        check_structure()
        check_sources()
        check_text_and_python()
        check_structured_files(args.strict)
        subprocess.run([sys.executable, str(ROOT / "scripts/verify_fixture_math.py")],
                       cwd=ROOT, check=True)
        if args.verify_release:
            check_release_manifest()
    except (ValueError, KeyError, OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"FAIL kit check: {exc}", file=sys.stderr)
        return 1
    print("Build-kit checks completed. Application implementation and experiments remain separate.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
