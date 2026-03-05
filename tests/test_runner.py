from __future__ import annotations

from typer.testing import CliRunner

from senator.cli import app
from senator.runner import build_debate_cmd, build_eval_cmd


def test_build_debate_cmd_uses_repo_path_when_cli_missing(monkeypatch, tmp_path):
    monkeypatch.setattr("shutil.which", lambda _: None)
    (tmp_path / "main.py").write_text("print('ok')")

    cmd = build_debate_cmd(
        question="Q",
        protocol="house_reps",
        provider="openai",
        model="llama3.1:8b",
        save_transcript="out.json",
        verbose=True,
        repo_path=str(tmp_path),
    )

    assert cmd[1].endswith("main.py")
    assert "debate" in cmd
    assert "--protocol" in cmd
    assert "house_reps" in cmd


def test_build_eval_cmd_contains_condition(monkeypatch, tmp_path):
    monkeypatch.setattr("shutil.which", lambda _: None)
    (tmp_path / "main.py").write_text("print('ok')")

    cmd = build_eval_cmd(
        suite="research",
        condition="house_reps",
        max_tasks=1,
        provider="openai",
        model=None,
        output="results",
        protocol_yaml=None,
        repo_path=str(tmp_path),
    )

    assert "eval" in cmd
    assert "--conditions" in cmd
    assert "house_reps" in cmd


def test_init_writes_bootstrap_files(tmp_path):
    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "init",
            "--path",
            str(tmp_path),
            "--agentdebate-repo",
            "/tmp/agentdebate",
        ],
    )
    assert result.exit_code == 0
    toml_text = (tmp_path / "senator.toml").read_text()
    assert 'default_protocol = "house_reps"' in toml_text
    assert 'repo_path = "/tmp/agentdebate"' in toml_text
    assert (tmp_path / ".env.senator.example").exists()
