from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from senator.runner import RunnerError, build_debate_cmd, build_eval_cmd, run_cmd

app = typer.Typer(help="Senator CLI: reusable wrapper for agentdebate protocols")
console = Console()


@app.command("run")
def run_debate(
    question: str = typer.Option(..., "--question", "-q", help="Debate question"),
    protocol: str = typer.Option("house_reps", help="Protocol name"),
    provider: str = typer.Option("openai", help="LLM provider"),
    model: str | None = typer.Option(None, help="Model name"),
    save_dir: Path = typer.Option(Path("outputs"), help="Directory for transcript output"),
    repo_path: str | None = typer.Option(None, help="Path to agentdebate repo if CLI is not installed"),
    verbose: bool = typer.Option(False, help="Pass --verbose through to agentdebate"),
) -> None:
    """Run one debate via agentdebate."""
    save_dir.mkdir(parents=True, exist_ok=True)
    save_transcript = str(save_dir / "debate_transcript.json")

    try:
        cmd = build_debate_cmd(
            question=question,
            protocol=protocol,
            provider=provider,
            model=model,
            save_transcript=save_transcript,
            verbose=verbose,
            repo_path=repo_path,
        )
    except RunnerError as exc:
        raise typer.Exit(code=_die(str(exc))) from exc

    console.print(f"[bold cyan]Running:[/bold cyan] {' '.join(cmd)}")
    code = run_cmd(cmd)
    if code != 0:
        raise typer.Exit(code=_die(f"agentdebate debate failed with exit code {code}"))

    console.print(f"[green]Transcript:[/green] {save_transcript}")


@app.command("eval")
def run_eval(
    suite: str = typer.Option("research", help="Task suite"),
    condition: str = typer.Option("house_reps", help="Condition name"),
    max_tasks: int = typer.Option(1, help="Max tasks"),
    provider: str = typer.Option("openai", help="LLM provider"),
    model: str | None = typer.Option(None, help="Model name"),
    output: Path = typer.Option(Path("results/senator"), help="Output directory"),
    protocol_yaml: str | None = typer.Option(None, help="Optional protocol YAML file"),
    repo_path: str | None = typer.Option(None, help="Path to agentdebate repo if CLI is not installed"),
) -> None:
    """Run an evaluation sweep via agentdebate."""
    output.mkdir(parents=True, exist_ok=True)

    try:
        cmd = build_eval_cmd(
            suite=suite,
            condition=condition,
            max_tasks=max_tasks,
            provider=provider,
            model=model,
            output=str(output),
            protocol_yaml=protocol_yaml,
            repo_path=repo_path,
        )
    except RunnerError as exc:
        raise typer.Exit(code=_die(str(exc))) from exc

    console.print(f"[bold cyan]Running:[/bold cyan] {' '.join(cmd)}")
    code = run_cmd(cmd)
    if code != 0:
        raise typer.Exit(code=_die(f"agentdebate eval failed with exit code {code}"))

    console.print(f"[green]Results:[/green] {output}")


@app.command("init")
def init_project(
    path: Path = typer.Option(Path("."), help="Target project directory"),
    agentdebate_repo: str | None = typer.Option(
        None, help="Optional absolute path to an agentdebate repo checkout"
    ),
    force: bool = typer.Option(False, help="Overwrite existing senator.toml if present"),
) -> None:
    """Bootstrap senator config files inside another project."""
    path.mkdir(parents=True, exist_ok=True)
    config_path = path / "senator.toml"
    env_example = path / ".env.senator.example"

    if config_path.exists() and not force:
        raise typer.Exit(code=_die(f"{config_path} already exists. Use --force to overwrite."))

    repo_line = f'repo_path = "{agentdebate_repo}"' if agentdebate_repo else "repo_path = null"
    config_text = (
        "[senator]\n"
        'default_protocol = "house_reps"\n'
        'default_provider = "openai"\n'
        f"{repo_line}\n"
        'default_output_dir = "results/senator"\n'
    )
    config_path.write_text(config_text)

    if not env_example.exists() or force:
        env_example.write_text(
            "OPENAI_API_KEY=ollama\n"
            "OPENAI_BASE_URL=http://localhost:11434/v1\n"
        )

    console.print(f"[green]Created:[/green] {config_path}")
    console.print(f"[green]Created:[/green] {env_example}")


def _die(message: str) -> int:
    console.print(f"[red]{message}[/red]")
    return 1
