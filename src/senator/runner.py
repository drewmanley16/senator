from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


class RunnerError(RuntimeError):
    """Raised when the wrapped agentdebate command cannot be resolved or fails."""


def _resolve_base_cmd(repo_path: str | None = None) -> list[str]:
    """Resolve how to invoke agentdebate.

    Priority:
    1) `agentdebate` on PATH
    2) `python <repo_path>/main.py` when repo_path is provided
    """
    cli = shutil.which("agentdebate")
    if cli:
        return [cli]

    if repo_path:
        main_py = Path(repo_path).expanduser().resolve() / "main.py"
        if main_py.exists():
            return [sys.executable, str(main_py)]

    raise RunnerError(
        "Could not find `agentdebate` on PATH and no valid --repo-path/main.py was provided."
    )


def build_debate_cmd(
    *,
    question: str,
    protocol: str,
    provider: str,
    model: str | None,
    save_transcript: str | None,
    verbose: bool,
    repo_path: str | None,
) -> list[str]:
    cmd = _resolve_base_cmd(repo_path) + [
        "debate",
        "--question",
        question,
        "--protocol",
        protocol,
        "--provider",
        provider,
    ]
    if model:
        cmd += ["--model", model]
    if save_transcript:
        cmd += ["--save-transcript", save_transcript]
    if verbose:
        cmd.append("--verbose")
    return cmd


def build_eval_cmd(
    *,
    suite: str,
    condition: str,
    max_tasks: int,
    provider: str,
    model: str | None,
    output: str,
    protocol_yaml: str | None,
    repo_path: str | None,
) -> list[str]:
    cmd = _resolve_base_cmd(repo_path) + [
        "eval",
        "--suite",
        suite,
        "--conditions",
        condition,
        "--max-tasks",
        str(max_tasks),
        "--provider",
        provider,
        "--output",
        output,
    ]
    if model:
        cmd += ["--model", model]
    if protocol_yaml:
        cmd += ["--protocol", protocol_yaml]
    return cmd


def run_cmd(cmd: list[str]) -> int:
    proc = subprocess.run(cmd)
    return proc.returncode
