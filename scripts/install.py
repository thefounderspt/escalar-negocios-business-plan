"""Prepare a separate Business Plan project. Python 3.10+.

Copies the skill and the workspace files into a new folder, never replacing the
mentee's work, and prepares the two libraries that write the Excel and PDF files.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
VERSION = "1.0.0"
PACKAGE_ID = "escalar-negocios-business-plan"
SKILL = "escalar-business-plan"
MARKER = ".escalar-business-plan.json"
LIBRARIES = ("openpyxl>=3.1", "fpdf2>=2.8")
FOLDERS = ("dados", "entregaveis")
# Files that belong to the mentee once created. No install or update replaces them.
MENTEE_FILES = {Path("REGISTO.md")}


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


# The workspace ignore file is stored without its dot. Kept as ".gitignore" it would
# apply inside this package and hide the REGISTO.md template from Git.
RENAMED = {Path("gitignore"): Path(".gitignore")}


def source_files() -> dict[Path, bytes]:
    files: dict[Path, bytes] = {}
    workspace = PACKAGE / "templates" / "workspace"
    for source in workspace.rglob("*"):
        if source.is_file():
            relative = source.relative_to(workspace)
            files[RENAMED.get(relative, relative)] = source.read_bytes()
    for source in (PACKAGE / "skills").rglob("*"):
        if source.is_file() and "__pycache__" not in source.parts and source.suffix != ".pyc":
            files[Path(".agents/skills") / source.relative_to(PACKAGE / "skills")] = source.read_bytes()
    files[Path(".claude/skills") / SKILL / "SKILL.md"] = (PACKAGE / "templates" / "claude-skill.md").read_bytes()
    return files


def write_new(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Never opens an existing file for writing.
    with path.open("xb") as stream:
        stream.write(content)


def install(destination: Path, update: bool = False) -> dict[str, object]:
    destination = destination.expanduser().resolve()
    if inside(destination, PACKAGE) or inside(PACKAGE, destination):
        raise ValueError("Escolhe uma pasta separada do pacote de instalação.")
    if destination.exists() and not destination.is_dir():
        raise ValueError("O destino não é uma pasta.")
    marker = destination / MARKER
    if marker.is_symlink() or not inside(marker, destination):
        raise ValueError("O identificador de instalação não pode apontar para fora do projeto.")
    existing = marker.is_file()
    installed_version = None
    if existing:
        try:
            identity = json.loads(marker.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            raise ValueError("Não foi possível ler o identificador do projeto.") from exc
        if not isinstance(identity, dict) or identity.get("package") != PACKAGE_ID:
            raise ValueError("A pasta pertence a outro pacote.")
        installed_version = identity.get("version")
        if installed_version != VERSION and not update:
            raise ValueError("A versão instalada é diferente. Repete com --update para atualizar a skill. "
                             "Os registos, os dados e os entregáveis não são alterados.")
    elif destination.exists() and any(destination.iterdir()):
        raise ValueError("A pasta tem conteúdo e não é um projeto Business Plan identificado. Usa uma pasta nova.")

    new: list[tuple[Path, bytes]] = []
    replaced: list[tuple[Path, bytes]] = []
    kept = 0
    # Check every conflict before writing anything.
    for relative, content in source_files().items():
        target = destination / relative
        if target.is_symlink() or not inside(target, destination):
            raise ValueError(f"Caminho fora do projeto: {relative.as_posix()}")
        for parent in target.parents:
            if parent == destination:
                break
            if parent.exists() and not parent.is_dir():
                raise ValueError(f"Era esperada uma pasta: {parent.relative_to(destination).as_posix()}")
        if not target.exists():
            new.append((target, content))
        elif not target.is_file():
            raise ValueError(f"Era esperado um ficheiro: {relative.as_posix()}")
        elif relative in MENTEE_FILES or target.read_bytes() == content:
            kept += 1
        elif update:
            replaced.append((target, content))
        else:
            raise ValueError(f"Ficheiro diferente preservado: {relative.as_posix()}. Não foi feita nenhuma alteração.")
    for folder in FOLDERS:
        target = destination / folder
        if target.is_symlink() or not inside(target, destination) or (target.exists() and not target.is_dir()):
            raise ValueError(f"Pasta de dados inválida: {folder}")

    destination.mkdir(parents=True, exist_ok=True)
    identity = json.dumps({"package": PACKAGE_ID, "version": VERSION}, ensure_ascii=False, indent=2) + "\n"
    if not existing:
        write_new(marker, identity.encode("utf-8"))
    elif installed_version != VERSION:
        marker.write_text(identity, encoding="utf-8", newline="\n")
    for target, content in new:
        write_new(target, content)
    for target, content in replaced:
        target.write_bytes(content)
    for folder in FOLDERS:
        (destination / folder).mkdir(exist_ok=True)
    return {
        "destino": str(destination),
        "versao": VERSION,
        "ficheiros_criados": len(new) + (0 if existing else 1),
        "ficheiros_atualizados": len(replaced),
        "ficheiros_preservados": kept,
        "proximo_passo": f"Ler AGENTS.md, .agents/skills/{SKILL}/SKILL.md e REGISTO.md; "
                         "começar ou retomar agora, na mesma conversa.",
    }


def environment_python(destination: Path) -> Path | None:
    for candidate in (destination / ".venv" / "Scripts" / "python.exe", destination / ".venv" / "bin" / "python"):
        if candidate.is_file():
            return candidate
    return None


def has_libraries(python: Path | str) -> bool:
    try:
        return subprocess.run([str(python), "-c", "import openpyxl, fpdf"], capture_output=True).returncode == 0
    except OSError:
        return False


def install_libraries(destination: Path) -> dict[str, str]:
    """Make openpyxl and fpdf2 available to the project. Failing here never undoes the install."""
    destination = destination.expanduser().resolve()
    if has_libraries(sys.executable):
        return {"estado": "prontas", "detalhe": "Disponíveis neste Python."}
    python = environment_python(destination)
    if python and has_libraries(python):
        return {"estado": "prontas", "detalhe": "Disponíveis em .venv."}
    environment = destination / ".venv"
    uv = shutil.which("uv")
    attempts = []
    if python is None:
        attempts.append([sys.executable, "-m", "venv", str(environment)])
        if uv:
            attempts.append([uv, "venv", "--allow-existing", str(environment)])
        for command in attempts:
            try:
                subprocess.run(command, capture_output=True, check=True)
            except (OSError, subprocess.CalledProcessError):
                continue
            python = environment_python(destination)
            if python:
                break
    if python is None:
        return {"estado": "por instalar", "detalhe": "Não foi possível criar o ambiente .venv. " + manual_steps()}
    installers = [[str(python), "-m", "pip", "install", "--disable-pip-version-check", *LIBRARIES]]
    if uv:
        installers.append([uv, "pip", "install", "--python", str(python), *LIBRARIES])
    for command in installers:
        try:
            subprocess.run(command, capture_output=True, check=True)
        except (OSError, subprocess.CalledProcessError):
            continue
        if has_libraries(python):
            return {"estado": "prontas", "detalhe": "Instaladas em .venv."}
    return {"estado": "por instalar",
            "detalhe": "Não foi possível instalar as bibliotecas (sem rede?). " + manual_steps()}


def manual_steps() -> str:
    names = " ".join(library.split(">=")[0] for library in LIBRARIES)
    return ("A conversa com o coach funciona; o Excel e os PDF precisam delas. Na pasta do projeto: "
            f"python -m venv .venv, depois .venv/bin/python -m pip install {names} "
            f"(Windows: .venv\\Scripts\\python -m pip install {names}).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Instalar o Coach Business Plan sem substituir trabalho existente.")
    parser.add_argument("--dest", required=True, type=Path, help="Pasta local separada para o projeto Business Plan")
    parser.add_argument("--update", action="store_true",
                        help="Atualiza a skill numa pasta já instalada. Registos, dados e entregáveis ficam intactos.")
    parser.add_argument("--skip-libraries", action="store_true", help="Não prepara as bibliotecas de Excel e PDF")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        result = install(args.dest, update=args.update)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Instalação interrompida: {exc}\n")
    if not args.skip_libraries:
        result["bibliotecas"] = install_libraries(args.dest)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
