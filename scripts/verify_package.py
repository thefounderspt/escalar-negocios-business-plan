"""Check the package: required files, skill header, local links, source workbooks and banned characters.

Standard library only.
"""

from __future__ import annotations

import html
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = "skills/escalar-business-plan"
REQUIRED = (
    "README.md", "SETUP.md", "AGENTS.md", "CLAUDE.md", "LICENSE", "requirements.txt",
    "docs/FIDELITY.md", "docs/VALIDATION.md", "scripts/install.py",
    "templates/claude-skill.md", "templates/workspace/AGENTS.md", "templates/workspace/CLAUDE.md",
    "templates/workspace/REGISTO.md", "templates/workspace/gitignore",
    f"{SKILL}/SKILL.md", f"{SKILL}/agents/openai.yaml",
    f"{SKILL}/scripts/bp.py", f"{SKILL}/scripts/model.py", f"{SKILL}/scripts/workbook.py", f"{SKILL}/scripts/pdf.py",
    f"{SKILL}/assets/financial-plan-services.xlsx", f"{SKILL}/assets/financial-plan-industry.xlsx",
    f"{SKILL}/assets/escalar-logo.png", f"{SKILL}/assets/escalar-background.jpg",
    f"{SKILL}/assets/fonts/Inter-Regular.ttf", f"{SKILL}/assets/fonts/Inter-Bold.ttf", f"{SKILL}/assets/fonts/OFL.txt",
    f"{SKILL}/assets/business-plan-completo.md", f"{SKILL}/assets/business-plan-uma-pagina.md",
    f"{SKILL}/assets/plano-90-dias.md",
    *(f"{SKILL}/references/{name}.md" for name in (
        "00-opening", "01-starting-point", "02-vision-and-ambition", "03-customer-and-market",
        "04-offer-and-differentiation", "05-growth-engine", "06-structure-and-capacity",
        "07-economic-plan-and-treasury", "08-bets-risks-and-choices", "09-execution-and-control",
        "10-closing", "financial-model", "deliverables")),
)
# The nine sheets of each source workbook, in order.
SHEETS = ("Como usar", "Resumo", "2026", "Pressupostos", "Ponte de receita", "Plano de estrutura",
          "Orçamento", "Tesouraria", "Cenário adverso")
TEXT_SUFFIXES = {".md", ".py", ".txt", ".yaml", ".yml", ".json", ".toml", ""}
# Characters the texts must not use: long dashes, curly quotes and angle quotes.
BANNED = {
    "\u2014": "travessão", "\u2013": "meia-risca", "\u2015": "barra horizontal", "\u2212": "sinal de menos tipográfico",
    "\u201c": "aspas curvas", "\u201d": "aspas curvas", "\u2018": "aspa curva", "\u2019": "aspa curva",
    "\u00ab": "aspas angulares", "\u00bb": "aspas angulares", "\u2026": "reticências tipográficas",
}
SKIPPED = {".git", "__pycache__", ".venv", "work"}


def text_files(root: Path):
    for path in root.rglob("*"):
        if path.is_file() and not SKIPPED.intersection(path.relative_to(root).parts) \
                and (path.suffix.lower() in TEXT_SUFFIXES and path.name != "LICENSE" or path.name == ".gitignore"):
            yield path


def verify(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    for relative in REQUIRED:
        if not (root / relative).is_file():
            errors.append(f"Falta {relative}")

    for path in text_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"Não é UTF-8: {path.relative_to(root).as_posix()}")
            continue
        relative = path.relative_to(root).as_posix()
        if relative != "scripts/verify_package.py":
            for number, line in enumerate(text.splitlines(), start=1):
                found = sorted({BANNED[char] for char in line if char in BANNED})
                if found:
                    errors.append(f"Carácter não permitido ({', '.join(found)}): {relative}:{number}")
        if path.suffix != ".md":
            continue
        if path.name == "SKILL.md" or relative == "templates/claude-skill.md":
            header = re.match(r"\A---\n(.*?)\n---", text, re.S)
            if not header or not re.search(r"^name: [a-z0-9-]+$", header.group(1), re.M) \
                    or not re.search(r"^description: [^:\n]+$", header.group(1), re.M):
                errors.append(f"Frontmatter inválido: {relative}")
        for reference in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"^(https?://|mailto:|#)", reference):
                continue
            target = reference.split("#", 1)[0]
            if not (path.parent / target).is_file():
                errors.append(f"Referência em falta: {relative} -> {target}")

    skills = list((root / "skills").glob("*/SKILL.md"))
    if len(skills) != 1:
        errors.append(f"Esperada uma skill; encontradas {len(skills)}.")

    for name, word in (("financial-plan-services.xlsx", "Serviços"), ("financial-plan-industry.xlsx", "Indústria")):
        book = root / SKILL / "assets" / name
        if not book.is_file():
            continue
        try:
            with zipfile.ZipFile(book) as archive:
                listing = archive.read("xl/workbook.xml").decode("utf-8")
                first = html.unescape(archive.read("xl/worksheets/sheet1.xml").decode("utf-8"))
        except (zipfile.BadZipFile, KeyError):
            errors.append(f"Ficheiro Excel inválido: {name}")
            continue
        sheets = tuple(re.findall(r'<sheet [^>]*name="([^"]+)"', listing))
        if sheets != SHEETS:
            errors.append(f"Folhas inesperadas em {name}: {', '.join(sheets)}")
        if f"Plano Financeiro · {word}" not in first:
            errors.append(f"{name} não é o plano financeiro de {word}.")

    for path in root.rglob("*"):
        if path.is_file() and not SKIPPED.intersection(path.relative_to(root).parts) \
                and path.suffix.lower() in (".pptx", ".pdf"):
            errors.append(f"Material da sessão ou entregável no pacote: {path.relative_to(root).as_posix()}")
    for path in root.rglob(".gitignore"):
        if path.parent != root and not SKIPPED.intersection(path.relative_to(root).parts):
            errors.append("Ficheiro .gitignore dentro do pacote, que esconde ficheiros do Git: "
                          + path.relative_to(root).as_posix())
    return errors


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    problems = verify()
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("Pacote íntegro: ficheiros, referências locais, planos financeiros e caracteres verificados.")
