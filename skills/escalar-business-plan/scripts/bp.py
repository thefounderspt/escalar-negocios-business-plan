"""Command line of the Business Plan coach: financial model, Excel and PDF deliverables.

Run from the project folder (the one that holds REGISTO.md):

    python .agents/skills/escalar-business-plan/scripts/bp.py <command>

Commands: init, check, excel, import-excel, sources, pdf, all.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
MARKER = ".escalar-business-plan.json"
DATA_FILE = Path("dados") / "modelo-financeiro.json"
OUTPUT = Path("entregaveis")
SOURCES = OUTPUT / "fontes"
WORKBOOK_NAME = "Business Plan 2027 - Plano Financeiro.xlsx"
DOCUMENTS = {
    # source file: (PDF name, kind)
    "business-plan-completo.md": ("Business Plan 2027 - Completo.pdf", "completo"),
    "business-plan-uma-pagina.md": ("Business Plan 2027 - Uma Página.pdf", "uma-pagina"),
    "plano-90-dias.md": ("Business Plan 2027 - Plano de 90 Dias.pdf", "execucao"),
}


def find_project(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    cwd = Path.cwd()
    for folder in (cwd, *cwd.parents):
        if (folder / MARKER).is_file():
            return folder
    installed = HERE.parents[3] if len(HERE.parents) > 3 else cwd
    return installed if (installed / MARKER).is_file() else cwd


def venv_python(project: Path) -> Path | None:
    for candidate in (project / ".venv" / "Scripts" / "python.exe", project / ".venv" / "bin" / "python"):
        if candidate.is_file():
            return candidate
    return None


def ensure_libraries(project: Path, needed: tuple[str, ...]) -> None:
    """Excel and PDF need two libraries. Use the project environment when this Python lacks them."""
    missing = []
    for name in needed:
        try:
            __import__(name)
        except ImportError:
            missing.append(name)
    if not missing:
        return
    other = venv_python(project)
    if other and Path(sys.executable).resolve() != other.resolve():
        raise SystemExit(subprocess.call([str(other), str(Path(__file__).resolve()), *sys.argv[1:]]))
    packages = " ".join({"openpyxl": "openpyxl", "fpdf": "fpdf2"}[name] for name in missing)
    sys.exit("Faltam bibliotecas para gerar os ficheiros. Na pasta do projeto, corre:\n"
             f"  python -m venv .venv\n  .venv/bin/python -m pip install {packages}   (macOS e Linux)\n"
             f"  .venv\\Scripts\\python -m pip install {packages}   (Windows)\n"
             "Depois repete o comando.")


def load_data(project: Path) -> dict:
    path = project / DATA_FILE
    if not path.is_file():
        sys.exit(f"Ainda não existe {DATA_FILE.as_posix()}. Cria-o com: bp.py init --type servicos (ou industria).")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        sys.exit(f"{DATA_FILE.as_posix()} não é JSON válido: {exc}")


def checked(project: Path):
    import model
    data = load_data(project)
    problems = model.validate(data)
    if problems:
        sys.exit("O modelo financeiro tem valores inválidos:\n- " + "\n- ".join(problems))
    return data, model.compute(data)


def command_init(project: Path, args) -> None:
    import model
    path = project / DATA_FILE
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        sys.exit(f"{DATA_FILE.as_posix()} já existe (tipo: {existing.get('tipo')}). Não foi alterado.")
    path.parent.mkdir(parents=True, exist_ok=True)
    data = model.empty_data(args.type, args.company or "")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Criado {DATA_FILE.as_posix()} para um negócio de {'serviços' if args.type == 'servicos' else 'indústria'}.")


def command_check(project: Path, args) -> None:
    import model
    data, results = checked(project)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return
    s = results["resumo"]
    industry = results["tipo"] == "industria"
    rows = [
        ("Receita 2026 (fecho)", model.euro(s["receita_2026"])),
        ("Receita 2027 (plano)", f"{model.euro(s['receita_2027'])}  {s['leitura_receita']}"),
        ("Margem bruta % 2026 / 2027", f"{model.pct(s['margem_bruta_pct_2026'])} / {model.pct(s['margem_bruta_pct_2027'])}  {s['leitura_margem']}"),
        ("Remuneração dos sócios pelo trabalho", model.euro(s["remuneracao_socios_2027"])),
        ("Resultado operacional", f"{model.euro(s['resultado_operacional_2027'])}  {s['leitura_resultado_operacional']}"),
        ("Resultado líquido", f"{model.euro(s['resultado_liquido_2027'])}  {s['leitura_resultado_liquido']}"),
        ("Margem líquida %", model.pct(s["margem_liquida_pct_2027"])),
        ("Tesouraria no fim do ano", model.euro(s["tesouraria_fim_2027"])),
        ("Tesouraria mínima no ano", f"{model.euro(s['tesouraria_minima'])} em {s['mes_maior_pressao']}  {s['leitura_tesouraria']}"),
        ("Meses abaixo da reserva mínima", model.count(s["meses_abaixo_reserva"])),
        ("Dividendos pretendidos", model.euro(s["dividendos_pretendidos"])),
        ("Limite indicativo de dividendos", f"{model.euro(s['limite_dividendos'])}  {s['verificacao_dividendos']}"),
        ("Maior custo mensal de estrutura", f"{model.euro(s['maior_custo_estrutura'])}  {s['leitura_estrutura']}"),
        ("Investimento total", f"{model.euro(s['investimento_total'])}  {s['leitura_investimento']}"),
        ("Ponte de receita e orçamento", s["ponte_e_orcamento"]),
        ("Resultado operacional (adverso)", model.euro(s["adverso_resultado_operacional"])),
        ("Tesouraria mínima (adverso)", f"{model.euro(s['adverso_tesouraria_minima'])}  {s['leitura_adverso']}"),
        ("Utilização máxima da capacidade" if industry else "Ocupação máxima da equipa",
         f"{model.pct(s['utilizacao_maxima'])} em {s['mes_maior_utilizacao']}  {s['leitura_capacidade']}"),
    ]
    if industry:
        rows.append(("Stock no fim do ano", f"{model.euro(s['stock_2027'])}  {s['leitura_stock']}"))
    print(f"Resumo do plano financeiro de 2027 · {results['empresa'] or 'empresa por definir'}")
    if not results["orcamento"]["receita_total"]:
        print("  O orçamento de 2027 ainda não tem receita. As leituras só fazem sentido depois de preenchido.")
    for label, value in rows:
        print(f"  {label}: {value}".replace(" ", " ").rstrip())
    found = model.alerts(results)
    print("Alertas que pedem uma decisão:" if found else "Sem alertas na folha Resumo.")
    for alert in found:
        print("  - " + alert.replace(" ", " "))
    pending = model.pending_items(data)
    if pending:
        print('Dados de 2026 marcados "Não sei":')
        for item in pending:
            print(f"  - {item['dado']}: {item['pendencia'] or 'sem responsável e prazo'}")


def command_excel(project: Path, args) -> Path:
    import workbook
    data, _ = checked(project)
    target = project / OUTPUT / WORKBOOK_NAME
    try:
        workbook.write(data, target)
    except PermissionError:
        sys.exit(f"Não foi possível gravar {target.name}. Fecha o ficheiro no Excel e repete.")
    print(f"Excel criado: {target.relative_to(project).as_posix()}")
    return target


def command_import(project: Path, args) -> None:
    import model
    import workbook
    source = Path(args.file).expanduser() if args.file else project / OUTPUT / WORKBOOK_NAME
    if not source.is_file():
        sys.exit(f"Não encontrei o ficheiro {source}.")
    data = workbook.read(source)
    target = project / DATA_FILE
    if target.is_file():
        previous = json.loads(target.read_text(encoding="utf-8"))
        if previous.get("tipo") != data["tipo"]:
            sys.exit("O Excel é de outro tipo de negócio. Nada foi alterado.")
        backup = project / "dados" / "historico" / f"modelo-financeiro-{datetime.now():%Y%m%d-%H%M%S}.json"
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, backup)
        print(f"Versão anterior guardada em {backup.relative_to(project).as_posix()}")
    problems = model.validate(data)
    if problems:
        sys.exit("O Excel tem valores inválidos:\n- " + "\n- ".join(problems))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Valores do Excel lidos para {DATA_FILE.as_posix()}.")


def command_sources(project: Path, args) -> None:
    folder = project / SOURCES
    folder.mkdir(parents=True, exist_ok=True)
    for name in DOCUMENTS:
        target = folder / name
        if target.exists():
            print(f"Mantido: {target.relative_to(project).as_posix()}")
        else:
            shutil.copy2(SKILL / "assets" / name, target)
            print(f"Criado: {target.relative_to(project).as_posix()}")


def command_pdf(project: Path, args) -> list[Path]:
    import pdf
    data = results = None
    if (project / DATA_FILE).is_file():
        data, results = checked(project)
    made = []
    for name, (pdf_name, kind) in DOCUMENTS.items():
        source = project / SOURCES / name
        if not source.is_file():
            print(f"Por escrever: {source.relative_to(project).as_posix()}")
            continue
        target = project / OUTPUT / pdf_name
        try:
            pdf.build(source.read_text(encoding="utf-8"), target, kind, results, data)
        except PermissionError:
            sys.exit(f"Não foi possível gravar {target.name}. Fecha o ficheiro e repete.")
        print(f"PDF criado: {target.relative_to(project).as_posix()}")
        made.append(target)
    return made


def main() -> None:
    parser = argparse.ArgumentParser(description="Business Plan 2027 · Escalar Negócios")
    parser.add_argument("--project", help="Project folder. Default: the folder that holds " + MARKER)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Create the financial model data file")
    init.add_argument("--type", required=True, choices=("servicos", "industria"))
    init.add_argument("--company", default="")
    check = commands.add_parser("check", help="Validate the model and print the summary and alerts")
    check.add_argument("--json", action="store_true", help="Print every result as JSON")
    commands.add_parser("excel", help="Write the monthly financial model in Excel")
    importer = commands.add_parser("import-excel", help="Read values changed in Excel back into the data file")
    importer.add_argument("file", nargs="?")
    commands.add_parser("sources", help="Create the Markdown sources of the three documents")
    commands.add_parser("pdf", help="Write the PDF documents from their Markdown sources")
    commands.add_parser("all", help="Write the Excel model and every PDF")
    args = parser.parse_args()

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, str(HERE))
    project = find_project(args.project)
    needs = {"excel": ("openpyxl",), "import-excel": ("openpyxl",), "pdf": ("fpdf",), "all": ("openpyxl", "fpdf")}
    ensure_libraries(project, needs.get(args.command, ()))

    if args.command == "init":
        command_init(project, args)
    elif args.command == "check":
        command_check(project, args)
    elif args.command == "excel":
        command_excel(project, args)
    elif args.command == "import-excel":
        command_import(project, args)
    elif args.command == "sources":
        command_sources(project, args)
    elif args.command == "pdf":
        command_pdf(project, args)
    elif args.command == "all":
        command_excel(project, args)
        command_pdf(project, args)


if __name__ == "__main__":
    main()
