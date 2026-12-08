"""Shared helpers for the tests: module loading, sample data and comparison with the source workbooks."""

from __future__ import annotations

import copy
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "escalar-business-plan"
SCRIPTS = SKILL / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import model  # noqa: E402

try:
    import openpyxl  # noqa: F401
    import fpdf  # noqa: F401
    LIBRARIES = True
except ImportError:
    LIBRARIES = False
NEEDS_LIBRARIES = "openpyxl and fpdf2 are needed: python -m pip install -r requirements.txt"


def load(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def illustrative(kind: str) -> dict:
    """The illustrative company of the source workbook, read as data."""
    import workbook
    return workbook.read(workbook.template_path(kind))


def variant(kind: str) -> dict:
    """A different company: gaps, other payment terms, seasonal costs and unusual structure lines."""
    data = copy.deepcopy(illustrative(kind))
    data["empresa"] = "Oficina Teste, Lda."
    data["pressupostos"].update({
        "tesouraria_inicial": 31000, "reserva_minima": 25000, "prazo_recebimento": 2, "prazo_pagamento": 0,
        "remuneracao_socios_mensal": 5200, "dividendos_pretendidos": 12000, "mes_dividendos": 12,
        "taxa_irc": 0.2, "limite_mensal_estrutura": 30000, "limite_investimento": 9000,
        "adverso_vendas": -0.2, "adverso_margem": -0.03, "adverso_atraso": 2})
    key = model.LINES_KEY[kind]
    data["ano_2026"][key] = data["ano_2026"][key][:2]
    lines = data["ano_2026"]["linhas"]
    lines["a_receber"]["fecho"] = 47000
    lines["a_pagar"]["fecho"] = None
    lines["margem_bruta"]["estado"] = "Não sei"
    lines["margem_bruta"]["pendencia"] = "Contabilista, até 20 de janeiro"
    budget_lines = data["orcamento"][key][:3]
    series = "receita" if kind == "servicos" else "unidades"
    for index, line in enumerate(budget_lines):
        line[series] = [round(value * (0.6 + 0.1 * index) + 37 * month) for month, value in enumerate(line[series])]
    data["orcamento"][key] = budget_lines
    first = model.STRUCTURE_COSTS[kind][0][0]
    data["orcamento"]["custos_estrutura"][first] = {
        "mensal": 9000, "por_mes": [None] * 6 + [11000, None, None, None, 12500, None]}
    data["orcamento"]["juros"] = {"mensal": None, "por_mes": None}
    data["estrutura"] = [
        {"funcao": "Coordenador", "tipo": "Pessoa", "hoje": 0, "necessario": 2, "gatilho": "Carteira acima de 30",
         "mes": 3, "custo_mensal": 2100, "capacidade": 90},
        {"funcao": "Sem mês definido", "tipo": "Tecnologia", "hoje": 0, "necessario": 1, "gatilho": None,
         "mes": None, "custo_mensal": 300, "capacidade": 0},
        {"funcao": "Já existe", "tipo": "Equipamento", "hoje": 3, "necessario": 2, "gatilho": "x",
         "mes": 1, "custo_mensal": 500, "capacidade": 10},
    ]
    data["ponte"]["base"]["valor"] = 410000
    data["ponte"]["perdas"]["valor"] = None
    data["ponte"]["novos_clientes"] = 9
    data["ponte"]["taxa_fecho"] = 0.3
    data["tesouraria"]["investimentos"] = [0, 0, 5000, None, 0, 0, 0, 2500, 0, 0, 0, 0]
    data["tesouraria"]["financiamento"] = [20000] + [0] * 11
    data["adverso"] = {"sinal": "Vendas 10% abaixo dois meses", "decisao": "Adiar o coordenador",
                       "quem_decide": "Sócios"}
    return data


SUMMARY_CELLS = [
    ("receita_2026", "B7"), ("receita_2027", "C7"), ("margem_bruta_pct_2026", "B9"), ("margem_bruta_pct_2027", "C9"),
    ("leitura_margem", "D9"), ("remuneracao_socios_2026", "B10"), ("remuneracao_socios_2027", "C10"),
    ("resultado_operacional_2026", "B11"), ("resultado_operacional_2027", "C11"),
    ("leitura_resultado_operacional", "D11"), ("resultado_liquido_2026", "B12"), ("resultado_liquido_2027", "C12"),
    ("leitura_resultado_liquido", "D12"), ("margem_liquida_pct_2026", "B13"), ("margem_liquida_pct_2027", "C13"),
    ("tesouraria_fim_2026", "B15"), ("tesouraria_fim_2027", "C15"), ("tesouraria_minima", "C16"),
    ("mes_maior_pressao", "C17"), ("meses_abaixo_reserva", "C18"), ("dividendos_2026", "B20"),
    ("dividendos_pretendidos", "C20"), ("limite_dividendos", "C21"), ("verificacao_dividendos", "C22"),
    ("maior_custo_estrutura", "C24"), ("leitura_estrutura", "D24"), ("investimento_total", "C25"),
    ("leitura_investimento", "D25"), ("ponte_e_orcamento", "C26"), ("adverso_resultado_operacional", "C28"),
    ("adverso_tesouraria_minima", "C29"), ("leitura_adverso", "D29"), ("utilizacao_maxima", "C31"),
    ("leitura_capacidade", "D31"), ("mes_maior_utilizacao", "C32"),
]
BUDGET_TOTALS = [
    ("receita", "receita_total"), ("custos_diretos", "custos_diretos_total"), ("margem_bruta", "margem_bruta_total"),
    ("margem_bruta_pct", "margem_bruta_pct_total"), ("utilizacao", "utilizacao_maxima"),
    ("estrutura", "estrutura_total"), ("ebitda", "ebitda_total"),
    ("resultado_operacional", "resultado_operacional_total"),
    ("resultado_antes_impostos", "resultado_antes_impostos_total"), ("irc", "irc_total"),
    ("resultado_liquido", "resultado_liquido_total"), ("margem_liquida_pct", "margem_liquida_pct_total"),
]


def compare_with_cached(path: Path) -> tuple[int, list[str]]:
    """Compare the engine with the values a spreadsheet application stored in the workbook.

    Returns how many values were compared and the list of differences.
    """
    import workbook
    from openpyxl import load_workbook

    data = workbook.read(path)
    kind = data["tipo"]
    results = model.compute(data)
    cached = load_workbook(path, data_only=True)
    compared = 0
    differences: list[str] = []

    def check(name: str, got, expected) -> None:
        nonlocal compared
        compared += 1
        if isinstance(expected, str) or isinstance(got, str):
            same = (got or "") == (expected or "")
        else:
            same = abs((got or 0) - (expected or 0)) < 1e-6 * max(1, abs(expected or 0))
        if not same:
            differences.append(f"{name}: engine {got!r}, workbook {expected!r}")

    sheet = cached["Orçamento"]
    rows = workbook.BUDGET[kind]["results"]
    for key, row in rows.items():
        for month, column in enumerate(workbook.MONTH_COLUMNS):
            check(f"Orçamento {key} {column}{row}", results["orcamento"][key][month], sheet[f"{column}{row}"].value)
    for key, total in BUDGET_TOTALS:
        check(f"Orçamento total {key}", results["orcamento"][total], sheet[f"O{rows[key]}"].value)

    sheet = cached["Tesouraria"]
    for key, row in workbook.TREASURY_RESULTS[kind].items():
        for month, column in enumerate(workbook.MONTH_COLUMNS):
            check(f"Tesouraria {key} {column}{row}", results["tesouraria"][key][month], sheet[f"{column}{row}"].value)

    sheet = cached["Cenário adverso"]
    for key, row in workbook.ADVERSE_RESULTS.items():
        for month, column in enumerate(workbook.MONTH_COLUMNS):
            check(f"Cenário adverso {key} {column}{row}", results["adverso"][key][month],
                  sheet[f"{column}{row}"].value)
    for key, cell in (("receita_total", "E25"), ("margem_bruta_total", "E26"), ("ebitda_total", "E27"),
                      ("resultado_operacional_total", "E28"), ("saldo_minimo", "E29"), ("meses_abaixo", "E30"),
                      ("mes_maior_pressao", "E31")):
        check(f"Cenário adverso {key}", results["adverso"][key], sheet[cell].value)

    sheet = cached["Ponte de receita"]
    for key, cell in (("receita_2026", "B5"), ("receita_prevista", "B11"), ("crescimento", "B12"),
                      ("peso_contratado", "B13"), ("receita_novos_clientes", "B17"), ("oportunidades_ano", "B21"),
                      ("oportunidades_mes", "B22"), ("receita_orcamento", "B25"), ("diferenca", "B26"),
                      ("estado", "B27")):
        check(f"Ponte de receita {key}", results["ponte"][key], sheet[cell].value)

    check("Plano de estrutura total", results["estrutura_total_2027"], cached["Plano de estrutura"]["I17"].value)

    sheet = cached["Resumo"]
    cells = list(SUMMARY_CELLS)
    if kind == "industria":
        cells += [("stock_2026", "B33"), ("stock_2027", "C33"), ("leitura_stock", "D33")]
    for key, cell in cells:
        check(f"Resumo {key}", results["resumo"][key], sheet[cell].value)

    sheet = cached["2026"]
    for key, column in (("realizado", "B"), ("fecho", "C"), ("meta", "D")):
        check(f"2026 receita {column}", results["ano_2026"]["receita"][key], sheet[f"{column}6"].value)
        check(f"2026 margem bruta % {column}", results["ano_2026"]["margem_bruta_pct"][key],
              sheet[f"{column}13"].value)
        check(f"2026 resultado operacional {column}", results["ano_2026"]["resultado_operacional"][key],
              sheet[f"{column}17"].value)
    return compared, differences


def pdf_pages(path: Path) -> int:
    return len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", Path(path).read_bytes()))


def formulas(path: Path) -> dict[str, dict[str, str]]:
    from openpyxl import load_workbook
    book = load_workbook(path)
    found: dict[str, dict[str, str]] = {}
    for sheet in book.worksheets:
        found[sheet.title] = {cell.coordinate: cell.value for row in sheet.iter_rows() for cell in row
                              if isinstance(cell.value, str) and cell.value.startswith("=")}
    return found
