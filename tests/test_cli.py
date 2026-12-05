"""Exercise the documented prompt catalog through its actual console entry point."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_json_catalog_records_can_be_retrieved_by_slug(tmp_path: Path) -> None:
    env = os.environ.copy()
    env.pop("PROMPTS_DIR", None)
    env.pop("PYTHONPATH", None)
    listed = subprocess.run(
        ["ai-prompts", "list", "--json"],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    records = json.loads(listed.stdout)
    assert isinstance(records, list)
    slug = "interactive-agents/minimal"
    minimal = next(record for record in records if record["slug"] == slug)
    retrieved = subprocess.run(
        ["ai-prompts", "get", slug, "--json"],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    document = json.loads(retrieved.stdout)
    assert document == minimal
    assert document["name"] == "Minimal"
    assert "# Hard Rules" in document["body"]
    assert "{% include" not in document["body"]


def test_readme_include_is_resolvable_by_cli(tmp_path: Path) -> None:
    readme = (REPO_ROOT / "README.md").read_text()
    example = re.search(r"```jinja\n\s*(\{% include .*? %\})\s*\n\s*```", readme)
    assert example is not None
    root = tmp_path / "prompts"
    shutil.copytree(REPO_ROOT / "prompts" / "shared", root / "shared")
    prompt = root / "interactive-agents" / "documented-example.md"
    prompt.parent.mkdir()
    prompt.write_text(f"---\nname: Documented example\n---\n\n{example.group(1)}\n")
    env = os.environ.copy()
    env["PROMPTS_DIR"] = str(root)
    env.pop("PYTHONPATH", None)
    retrieved = subprocess.run(
        ["ai-prompts", "get", "interactive-agents/documented-example", "--json"],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    document = json.loads(retrieved.stdout)
    hard_rules = (root / "shared/modules/global/hard-rules.md").read_text()
    assert document["name"] == "Documented example"
    assert document["body"].strip() == hard_rules.strip()
