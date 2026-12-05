[![Ko-Fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/I2I57UKJ8)

# AI Prompts

Centralized reusable prompt library. `ai-prompts` is the canonical CLI for listing prompts and retrieving a document by catalog slug; Python callers can use the same catalog through `ai_prompts.list_prompts()` and `ai_prompts.get_prompt(slug)`. Template rendering and model execution are separate operations.

## Features

- Catalog of reusable prompt templates organized by slug
- CLI for listing and retrieving prompt documents with metadata
- `uvx`-installable with no local setup required for read-only use

## Direct Use

```bash
uvx --from git+https://github.com/dzackgarza/ai-prompts.git ai-prompts list --json
uvx --from git+https://github.com/dzackgarza/ai-prompts.git ai-prompts get interactive-agents/minimal --json
```

## Commands

- `ai-prompts list` prints one slug and display name per line. With `--json`, it returns an array of prompt records, each with a `slug` field (not an object keyed by slug).
- `ai-prompts get <slug>` prints one prompt document, including its frontmatter. With `--json`, it returns the corresponding record with `slug`, `name`, `description`, `mode`, `model`, `text`, `frontmatter`, and `body`. Literal includes are expanded; runtime template bindings remain for the rendering engine.

## Development

From a checkout:

```bash
uv sync --locked --group dev
uv run --locked pytest
uv build
```

## Workflow

### Prompt Sourcing

The library supports two sourcing modes:

1. **Published package (uvx)**: The `uvx --from git+https://github.com/dzackgarza/ai-prompts.git` commands above install the package from GitHub. With no override, the CLI reads prompts bundled in the installed package.

2. **Local override**: Set `PROMPTS_DIR` to the prompt root to read uncommitted prompts instead of the bundled catalog. From a checkout, the same CLI can retrieve those documents:

```bash
PROMPTS_DIR="$PWD/prompts" uvx --from . ai-prompts get interactive-agents/minimal
```

### Adding a New Prompt

1. Create the template in `prompts/` with YAML frontmatter and Jinja2 body
2. Use **prompts-root-relative** paths for includes (not relative to the template's location):
   
   ```jinja
   {% include "shared/modules/global/hard-rules.md" %}
   ```
   
   This ensures includes work consistently regardless of where the template is located.
3. Place shared guidelines under `prompts/shared/modules/` (global guidelines in `prompts/shared/modules/global/`).
4. Use the path relative to the prompt root without `.md` as the slug; a directory containing `prompt.md` uses the directory path as its slug.

### Testing Locally

Verify catalog retrieval and literal includes through the public CLI before publishing:

```bash
PROMPTS_DIR="$PWD/prompts" uvx --from . ai-prompts list --json
PROMPTS_DIR="$PWD/prompts" uvx --from . ai-prompts get interactive-agents/minimal --json
```

For a newly authored prompt, substitute its slug for `interactive-agents/minimal`. To evaluate runtime Jinja bindings, pass the retrieved document text to [llm-templating-engine](https://github.com/dzackgarza/llm-templating-engine); it is a renderer, not an alternative slug catalog.

### Publishing

Push your changes to make prompts available via the GitHub package. Use `uvx --refresh --from git+https://github.com/dzackgarza/ai-prompts.git ai-prompts get interactive-agents/minimal` to refresh a cached installation when checking a published change.

### Compiling Agents

The CLI can be used to build compiled agent files by piping output to other tools:

```bash
# Get a prompt and pipe to a compiler
uvx --from git+https://github.com/dzackgarza/ai-prompts.git ai-prompts get interactive-agents/minimal \
  | uv run opencode-permission-policy-compiler \
  > compiled-agents/minimal.md

# Fetch a specific slug (use --json for structured output)
uvx --from git+https://github.com/dzackgarza/ai-prompts.git ai-prompts get interactive-agents/autonomous --json
```

### Important Notes

- **Includes must be in the body**, not in frontmatter fields like `system_template`. The catalog expands literal includes in the body; evaluating runtime bindings belongs to the renderer.
- Include paths are resolved from the prompts root (not relative to the template location).

## Downstream ownership

Catalog slugs belong to `ai-prompts`. Adapters should call its CLI or import its catalog API rather than construct file paths from slugs. Rendering a caller-supplied path or document is not catalog lookup.

The following source revisions establish the current consumer boundary:

- [prompt-transformer-manager](https://github.com/dzackgarza/prompt-transformer-manager/blob/ca279649e11851021ebe348e56a9a543eb07ad7f/src/prompt_transformer_manager/core.py#L138-L161) retrieves catalog documents with `uvx ... ai-prompts get <slug>` and delegates rendering separately. The [archived OpenCode prompt-transformer adapter](https://github.com/dzackgarza/opencode-plugin-prompt-transformer/blob/e48f01bfd3c623d61695a2b154a68b5487ae3dd0/src/index.ts#L6-L30) delegates to that manager instead of implementing lookup.
- [llm-runner](https://github.com/dzackgarza/llm-runner/blob/6068a141936af46b5a185ab91086dca919a9b263/src/llm_runner/run_templates.py#L94-L100) passes the caller's template reference to [llm-templating-engine](https://github.com/dzackgarza/llm-templating-engine/blob/b18629cafaf5203a4929497f55f07efc81a04554/src/llm_templating_engine/core.py#L239-L260). That path/text rendering interface does not retrieve catalog slugs.
- **Existing nonconformance:** the standalone [improved-jules-cli](https://github.com/dzackgarza/improved-jules-cli/blob/029dad00edb68d90e3cd93154dc5d3f3c85ddf2f/improved_jules_cli/config.py#L54-L99) constructs `prompts/{slug}.md` in a separate checkout and invokes the renderer directly. This is not a supported second catalog API; it bypasses the canonical slug resolver (including directory-style slugs and bundled resources). Catalog consumers should retrieve the document through `ai-prompts` instead. No policy exemption is implied.
