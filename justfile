set fallback := true
repo_root := justfile_directory()
qc_justfile := env_var_or_default("QC_JUSTFILE", "/home/dzack/ai/quality-control/justfile")
ai_justfile := env_var_or_default("AI_JUSTFILE", "/home/dzack/ai/justfile")

[private]
default:
    @just test

[private]
install:
    #!/usr/bin/env bash
    set -euo pipefail
    cd "{{repo_root}}"
    exec uv sync --group dev

[private]
test:
    @just --justfile "{{ qc_justfile }}" --working-directory "{{ repo_root }}" test

[private]
build:
    uv build

[private]
bump-patch: test
    uv version --bump patch
    git add pyproject.toml uv.lock
    git commit -m "chore: bump version to v$(uv version | awk '{print $2}')"
    git tag "v$(uv version | awk '{print $2}')"

[private]
bump-minor: test
    uv version --bump minor
    git add pyproject.toml uv.lock
    git commit -m "chore: bump version to v$(uv version | awk '{print $2}')"
    git tag "v$(uv version | awk '{print $2}')"

[private]
release: test
    git push && git push --tags

[private]
compile-agents:
    @just --justfile "{{ ai_justfile }}" --working-directory "{{ repo_root }}" build-agents

[doc("Run one test file or an exact case in that file.")]
test-file file case="":
    @ai-test-focus --runner pytest --file {{quote(file)}} {{if case == "" { "" } else { "--case " + quote(case) }}}

[private]
test-commit:
    @ai-review-ci local-check --scope staged

[private]
test-push:
    @ai-review-ci local-check --scope push
