"""Verify fresh Copier projects and tagged updates in isolated Git repositories."""

import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory

from uv import find_uv_bin

ROOT = Path(__file__).resolve().parents[1]
COPIER = (sys.executable, "-m", "copier")
UV = find_uv_bin()
PRESETS = {"base": "inventory-importer", "agent": "support-assistant"}


def run(*args: str, cwd: Path, capture: bool = False) -> str:
    print("+", subprocess.list2cmdline(args), flush=True)
    result = subprocess.run(
        args,
        cwd=cwd,
        check=True,
        stdout=subprocess.PIPE if capture else None,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip() if capture else ""


def init_git(directory: Path) -> None:
    run("git", "init", "--quiet", cwd=directory)
    run("git", "config", "user.name", "Template Verification", cwd=directory)
    run("git", "config", "user.email", "template-verification@example.invalid", cwd=directory)
    run("git", "config", "commit.gpgsign", "false", cwd=directory)
    run("git", "config", "core.autocrlf", "false", cwd=directory)


def commit(directory: Path, message: str) -> None:
    run("git", "add", "--all", cwd=directory)
    run("git", "commit", "--quiet", "-m", message, cwd=directory)


def verify_generated_project(project: Path, preset: str) -> None:
    package = project.name.replace("-", "_") + "_app"
    agent = preset == "agent"
    manifest = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    assert manifest["project"]["name"] == project.name
    assert manifest["project"]["scripts"][project.name] == f"{package}.cli:main"
    assert (project / "src" / package / "cli.py").is_file()
    assert (project / "src" / package / "graph.py").is_file() == agent
    assert (project / "tests/integration/test_harness.py").is_file() == agent
    graph_config = project / "langgraph.json"
    assert graph_config.is_file() == agent
    if agent:
        config = json.loads(graph_config.read_text(encoding="utf-8"))
        assert config["graphs"]["agent"] == f"{package}.graph:server_graph"
        assert "$schema" not in config

    run(UV, "sync", cwd=project)
    run(UV, "run", "--locked", "ruff", "check", ".", cwd=project)
    run(UV, "run", "--locked", "ruff", "format", "--check", ".", cwd=project)
    run(UV, "run", "--locked", "python", "-m", "pytest", "-q", cwd=project)
    output = run(UV, "run", "--locked", project.name, "hello   world", cwd=project, capture=True)
    assert output == "hello world", output
    if agent:
        run(
            UV,
            "run",
            "--locked",
            "--group",
            "studio",
            "python",
            "-X",
            "utf8",
            "-m",
            "langgraph_cli",
            "validate",
            cwd=project,
        )
    run(UV, "build", cwd=project)
    assert any((project / "dist").glob("*.whl"))
    assert any((project / "dist").glob("*.tar.gz"))


def main() -> None:
    with TemporaryDirectory(prefix="copier-check-") as temporary:
        work = Path(temporary).resolve()
        source = work / "template"
        source.mkdir()
        shutil.copy2(ROOT / "copier.yml", source)
        shutil.copytree(
            ROOT / "template", source / "template", ignore=shutil.ignore_patterns("__pycache__")
        )
        init_git(source)
        commit(source, "Initial template")
        run("git", "tag", "v0.1.0", cwd=source)

        for preset, name in PRESETS.items():
            project = work / name
            run(
                *COPIER,
                "copy",
                "--defaults",
                "--vcs-ref",
                "v0.1.0",
                "--data",
                f"preset={preset}",
                "--data",
                f"project_name={name}",
                str(source),
                str(project),
                cwd=work,
            )
            verify_generated_project(project, preset)
            init_git(project)
            commit(project, "Generated project")
            (project / "business_rules.py").write_text('POLICY = "local"\n', encoding="utf-8")
            commit(project, "Add project business rules")

        marker = "## Updated template documentation"
        template_readme = source / "template/README.md.jinja"
        with template_readme.open("a", encoding="utf-8") as readme:
            readme.write(f"\n{marker}\n")
        commit(source, "Update template documentation")
        run("git", "tag", "v0.2.0", cwd=source)

        for name in PRESETS.values():
            project = work / name
            run(*COPIER, "update", "--defaults", "--vcs-ref", "v0.2.0", cwd=project)
            assert marker in (project / "README.md").read_text(encoding="utf-8")
            assert (project / "business_rules.py").read_text(
                encoding="utf-8"
            ) == 'POLICY = "local"\n'
            changed = run("git", "status", "--porcelain", cwd=project, capture=True)
            assert {line.strip() for line in changed.splitlines()} == {
                "M .copier-answers.yml",
                "M README.md",
            }, changed
            assert "v0.2.0" in (project / ".copier-answers.yml").read_text(encoding="utf-8")


if __name__ == "__main__":
    main()
