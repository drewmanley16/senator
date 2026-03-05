# senator

A reusable package + CLI that runs the `agentdebate` engine from other projects.

## What it does

- Standardizes how you run debate protocols (especially `house_reps`)
- Works with either:
  - installed `agentdebate` CLI, or
  - direct path to an `agentdebate` repo (`--repo-path`)
- Exposes simple commands for single runs and eval sweeps

## Install (dev)

```bash
cd senator
pip install -e .
```

## Usage

### Single debate

```bash
senator run \
  --question "Construct a reproducibility checklist for an AI-debate research repo." \
  --protocol house_reps \
  --provider openai \
  --model llama3.1:8b \
  --save-dir ./outputs
```

### Evaluation sweep

```bash
senator eval \
  --suite research \
  --condition house_reps \
  --max-tasks 1 \
  --provider openai \
  --model llama3.1:8b \
  --output ./results
```

### If `agentdebate` is not on PATH

```bash
senator eval --repo-path /path/to/agentdebate ...
```

### Bootstrap in another project

```bash
senator init --path /path/to/your-project --agentdebate-repo /path/to/agentdebate
```

This creates:

- `senator.toml` (default protocol/provider/output/repo settings)
- `.env.senator.example` (Ollama/OpenAI-compatible env template)

## Notes

- `senator` forwards through to `agentdebate` and streams logs/output.
- To use Ollama in OpenAI-compatible mode, set env vars before running:

```bash
export OPENAI_API_KEY=ollama
export OPENAI_BASE_URL=http://localhost:11434/v1
```

## CI

GitHub Actions workflow is included at `.github/workflows/ci.yml` and runs
tests on Python 3.10/3.11/3.12.
