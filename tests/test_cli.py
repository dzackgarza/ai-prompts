"""Exercise the documented prompt catalog through its actual console entry point."""

import json
import os
import re
import shutil
import subprocess
import sysconfig
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _run_cli(cwd: Path, *args: str, prompts_dir: Path | None = None) -> str:
    env = os.environ.copy()
    env.pop("PROMPTS_DIR", None)
    env.pop("PYTHONPATH", None)
    if prompts_dir is not None:
        env["PROMPTS_DIR"] = str(prompts_dir)
    executable = Path(sysconfig.get_path("scripts")) / "ai-prompts"
    return subprocess.run(
        [str(executable), *args],
        cwd=cwd,
        env=env,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    ).stdout


def test_json_catalog_records_can_be_retrieved_by_slug(tmp_path: Path) -> None:
    records = json.loads(_run_cli(tmp_path, "list", "--json"))
    assert isinstance(records, list)
    slug = "interactive-agents/minimal"
    minimal = next(record for record in records if record["slug"] == slug)
    document = json.loads(_run_cli(tmp_path, "get", slug, "--json"))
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
    document = json.loads(_run_cli(tmp_path, "get", "interactive-agents/documented-example", "--json", prompts_dir=root))
    hard_rules = (root / "shared/modules/global/hard-rules.md").read_text()
    assert document["name"] == "Documented example"
    assert document["body"].strip() == hard_rules.strip()
