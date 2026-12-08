"""Read and write the Escalar Negocios financial workbook.

The two source workbooks ship untouched in assets/. Writing fills only the input
cells, so every formula, colour, list and alert stays exactly as authored.
Needs openpyxl.
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

import model

ASSETS = Path(__file__).resolve().parents[1] / "assets"
TEMPLATES = {"servicos": "financial-plan-services.xlsx", "industria": "financial-plan-industry.xlsx"}
LINE_WORD = {"servicos": "Oferta", "industria": "Produto"}
MONTH_COLUMNS = "CDEFGHIJKLMN"

# Sheet 2026: row of each line. Rows 7 to 10 hold the revenue lines.
ROWS_2026 = {
    "receita": 6, "margem_bruta": 12, "custos_fixos": 15, "custo_equipa": 16, "resultado_liquido": 18,
    "disponibilidades": 20, "a_receber": 21, "a_pagar": 22, "divida": 23, "prestacoes_divida": 24,
    "clientes_ativos": 26, "clientes_novos": 27, "clientes_perdidos": 28, "peso_3_maiores": 29,
    "remuneracao_socios": 31, "dividendos": 32, "entradas_socios": 33,
    "horas_fundador": 35, "funcoes_fundador": 36,
    "pessoas_faturaveis": 38, "horas_faturaveis_mes": 39, "ocupacao_media": 40,
    "existencias": 38, "capacidade_instalada": 39, "utilizacao_media": 40,
}
FIRST_2026_LINE_ROW = 7
COLUMNS_2026 = {"realizado": "B", "fecho": "C", "meta": "D"}

# Sheet Pressupostos: cell of each assumption. Cells marked True hold a formula
# that links to the 2026 sheet and may be overwritten with a number.
ASSUMPTION_CELLS = {
    "common": {
        "tesouraria_inicial": ("B8", True), "reserva_minima": ("B9", False),
        "prazo_recebimento": ("B10", False), "prazo_pagamento": ("B11", False),
        "remuneracao_socios_mensal": ("B13", False), "dividendos_pretendidos": ("B14", False),
        "mes_dividendos": ("B15", False), "taxa_irc": ("B17", False),
        "limite_mensal_estrutura": ("B19", False), "limite_investimento": ("B20", False),
        "adverso_vendas": ("B26", False), "adverso_margem": ("B27", False), "adverso_atraso": ("B28", False),
    },
    "servicos": {"preco_medio_hora": ("B22", False), "horas_faturaveis_inicio": ("B23", True),
                 "ocupacao_maxima": ("B24", False)},
    "industria": {"capacidade_inicio": ("B22", True), "utilizacao_maxima": ("B23", False),
                  "stock_meses": ("B24", False)},
}

BRIDGE_ROW = {"base": 6, "perdas": 7, "expansao": 8, "preco": 9, "novos": 10}
FUNNEL_CELLS = {"novos_clientes": "B16", "receita_media_novo_cliente": "B18", "fator_entrada": "B19", "taxa_fecho": "B20"}

STRUCTURE_FIRST_ROW = 5
STRUCTURE_COLUMNS = {"funcao": "A", "tipo": "B", "hoje": "C", "necessario": "D", "gatilho": "E",
                     "mes": "F", "custo_mensal": "G", "capacidade": "V"}

# Sheet Orçamento: where the inputs and the results sit in each workbook.
BUDGET = {
    "servicos": {
        "lines_first_row": 6, "structure_first_row": 30, "amortizacoes": 41, "juros": 43,
        "results": {"receita": 11, "custos_diretos": 19, "margem_bruta": 21, "margem_bruta_pct": 22,
                    "capacidade_necessaria": 25, "capacidade_disponivel": 26, "utilizacao": 27,
                    "reforcos": 36, "estrutura": 38, "ebitda": 40, "resultado_operacional": 42,
                    "resultado_antes_impostos": 44, "irc": 45, "resultado_liquido": 46, "margem_liquida_pct": 47},
    },
    "industria": {
        "lines_first_row": 6, "unit_cost_first_row": 22, "structure_first_row": 38, "amortizacoes": 52, "juros": 54,
        "results": {"unidades": 11, "receita": 19, "custos_diretos": 27, "margem_bruta": 29, "margem_bruta_pct": 30,
                    "capacidade_necessaria": 33, "capacidade_disponivel": 34, "utilizacao": 35,
                    "reforcos": 47, "estrutura": 49, "ebitda": 51, "resultado_operacional": 53,
                    "resultado_antes_impostos": 55, "irc": 56, "resultado_liquido": 57, "margem_liquida_pct": 58},
    },
}

TREASURY_INPUT_ROWS = {"financiamento": 11, "entradas_socios": 12, "amortizacao_divida": 19, "impostos": 20,
                       "investimentos": 21}
TREASURY_RESULTS = {
    "servicos": {"saldo_inicial": 7, "recebimentos": 10, "entradas": 13, "pagamentos_fornecedores": 16,
                 "estrutura": 17, "juros": 18, "dividendos": 22, "saidas": 23, "fluxo": 25, "saldo_final": 26,
                 "folga": 28},
    "industria": {"saldo_inicial": 7, "recebimentos": 10, "entradas": 13, "pagamentos_fornecedores": 16,
                  "estrutura": 17, "juros": 18, "aumento_stock": 22, "dividendos": 23, "saidas": 24, "fluxo": 26,
                  "saldo_final": 27, "folga": 29, "existencias": 31},
}
ADVERSE_RESULTS = {"receita": 7, "margem_bruta_pct": 8, "margem_bruta": 9, "custos_diretos": 10, "ebitda": 12,
                   "resultado_operacional": 13, "recebimentos": 17, "pagamentos": 18, "restantes": 19,
                   "saldo_final": 20}
ADVERSE_TEXT_CELLS = {"sinal": "C34", "decisao": "C35", "quem_decide": "C36"}

# Notes of the source workbooks that describe the illustrative example. In the
# mentee's own workbook they are replaced by a note that fits a filled plan.
NOTES = {
    "Como usar": {"C5": "Os valores preenchidos vêm das respostas dadas ao Coach Business Plan. "
                        "Confirma-os e altera-os sempre que tiveres dados melhores."},
    "2026": {"A42": "A coluna 'Estado' tem uma lista: Sei, Estimativa, Não sei."},
    "Ponte de receita": {"A29": "A diferença tolerada entre a ponte e o orçamento é de 2%."},
    "Plano de estrutura": {"A19": "Gatilho: o sinal objetivo que justifica o reforço. "
                                  "Mês de entrada: conta com o tempo de recrutamento e integração."},
    "Tesouraria": {"*": "Recebimentos e pagamentos seguem os prazos da folha Pressupostos. "
                        "Nos primeiros meses entram os valores a receber e a pagar de 2026."},
    "Orçamento": {
        "servicos": "Custos de estrutura: escreve o valor mensal na coluna B; podes escrever por cima de um mês "
                    "para refletir sazonalidade.",
        "industria": "Unidades equivalentes: a capacidade mede-se numa unidade comum a todos os produtos. "
                     "Custos de estrutura: escreve o valor mensal na coluna B; podes escrever por cima de um mês "
                     "para refletir sazonalidade.",
    },
}
NOTE_CELLS = {"servicos": {"Orçamento": "A49", "Tesouraria": "A31"}, "industria": {"Orçamento": "A60", "Tesouraria": "A33"}}


def template_path(business_type: str) -> Path:
    return ASSETS / TEMPLATES[business_type]


def detect_type(workbook) -> str:
    title = str(workbook["Como usar"]["A1"].value or "")
    if "Serviços" in title:
        return "servicos"
    if "Indústria" in title:
        return "industria"
    raise ValueError("Este ficheiro não é um plano financeiro do Business Plan 2027.")


def _is_formula(value) -> bool:
    return isinstance(value, str) and value.startswith("=")


def _plain(value):
    return None if _is_formula(value) or value == "" else value


def write(data: dict, destination: Path) -> Path:
    """Fill the matching source workbook with the data and save it at destination."""
    business_type = data["tipo"]
    book = load_workbook(template_path(business_type))
    word = LINE_WORD[business_type]
    lines_key = model.LINES_KEY[business_type]

    # 2026
    sheet = book["2026"]
    year = data.get("ano_2026") or {}
    lines_2026 = list(year.get(lines_key) or [])
    for i in range(model.MAX_2026_LINES):
        row = FIRST_2026_LINE_ROW + i
        line = lines_2026[i] if i < len(lines_2026) else {}
        name = (line.get("nome") or "").strip()
        sheet[f"A{row}"] = f"{word} {i + 1} · {name}" if name else f"{word} {i + 1}"
        sheet[f"B{row}"] = line.get("realizado")
        sheet[f"C{row}"] = line.get("fecho")
        sheet[f"F{row}"] = line.get("estado")
        sheet[f"G{row}"] = line.get("pendencia")
    valid_keys = [k for k, _ in model.LINES_2026_COMMON + model.LINES_2026_TYPE[business_type]]
    for key in valid_keys:
        row = ROWS_2026[key]
        line = (year.get("linhas") or {}).get(key) or {}
        for column_key, column in COLUMNS_2026.items():
            if key == "receita" and column != "D":
                continue  # the revenue total is a sum of its lines
            sheet[f"{column}{row}"] = line.get(column_key)
        sheet[f"F{row}"] = line.get("estado")
        sheet[f"G{row}"] = line.get("pendencia")

    # Pressupostos
    sheet = book["Pressupostos"]
    sheet["B6"] = data.get("empresa") or None
    assumptions = data.get("pressupostos") or {}
    for key, (cell, linked) in {**ASSUMPTION_CELLS["common"], **ASSUMPTION_CELLS[business_type]}.items():
        value = assumptions.get(key)
        if linked and value is None:
            continue  # keep the link to the 2026 sheet
        sheet[cell] = value

    # Ponte de receita
    sheet = book["Ponte de receita"]
    bridge = data.get("ponte") or {}
    for key, row in BRIDGE_ROW.items():
        line = bridge.get(key) or {}
        if key != "novos":
            sheet[f"B{row}"] = line.get("valor")
        sheet[f"C{row}"] = line.get("tipo")
        sheet[f"D{row}"] = line.get("como_sabemos")
    for key, cell in FUNNEL_CELLS.items():
        sheet[cell] = bridge.get(key)

    # Plano de estrutura
    sheet = book["Plano de estrutura"]
    structure = list(data.get("estrutura") or [])
    for i in range(model.MAX_STRUCTURE_LINES):
        row = STRUCTURE_FIRST_ROW + i
        line = structure[i] if i < len(structure) else {}
        for key, column in STRUCTURE_COLUMNS.items():
            sheet[f"{column}{row}"] = line.get(key)

    # Orçamento
    sheet = book["Orçamento"]
    layout = BUDGET[business_type]
    budget = data.get("orcamento") or {}
    budget_lines = list(budget.get(lines_key) or [])
    for i in range(model.MAX_BUDGET_LINES):
        row = layout["lines_first_row"] + i
        line = budget_lines[i] if i < len(budget_lines) else {}
        sheet[f"A{row}"] = (line.get("nome") or "").strip() or f"{word} {i + 1}"
        if business_type == "servicos":
            sheet[f"B{row}"] = line.get("margem") if line else 0
            series = line.get("receita")
        else:
            sheet[f"B{row}"] = line.get("preco") if line else 0
            sheet[f"B{layout['unit_cost_first_row'] + i}"] = line.get("custo_unitario") if line else 0
            series = line.get("unidades")
        series = list(series or [])
        for m, column in enumerate(MONTH_COLUMNS):
            sheet[f"{column}{row}"] = series[m] if m < len(series) and series[m] is not None else 0

    def write_monthly(row: int, entry) -> None:
        if model.is_number(entry):
            entry = {"mensal": entry}
        entry = entry or {}
        sheet[f"B{row}"] = entry.get("mensal")
        overrides = list(entry.get("por_mes") or [])
        for m, column in enumerate(MONTH_COLUMNS):
            if m < len(overrides) and model.is_number(overrides[m]):
                sheet[f"{column}{row}"] = overrides[m]

    costs = budget.get("custos_estrutura") or {}
    for i, (key, _) in enumerate(model.STRUCTURE_COSTS[business_type]):
        write_monthly(layout["structure_first_row"] + i, costs.get(key))
    write_monthly(layout["amortizacoes"], budget.get("amortizacoes"))
    write_monthly(layout["juros"], budget.get("juros"))

    # Tesouraria
    sheet = book["Tesouraria"]
    treasury = data.get("tesouraria") or {}
    for key, row in TREASURY_INPUT_ROWS.items():
        series = list(treasury.get(key) or [])
        for m, column in enumerate(MONTH_COLUMNS):
            sheet[f"{column}{row}"] = series[m] if m < len(series) and series[m] is not None else 0

    # Cenário adverso
    sheet = book["Cenário adverso"]
    adverse = data.get("adverso") or {}
    for key, cell in ADVERSE_TEXT_CELLS.items():
        sheet[cell] = adverse.get(key)

    # Notes
    for sheet_name, cells in NOTES.items():
        if sheet_name in ("Orçamento", "Tesouraria"):
            text = cells.get(business_type) or cells.get("*")
            book[sheet_name][NOTE_CELLS[business_type][sheet_name]] = text
        else:
            for cell, text in cells.items():
                book[sheet_name][cell] = text

    book.calculation.fullCalcOnLoad = True
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    book.save(destination)
    return destination


def read(source: Path) -> dict:
    """Read the input cells of a financial workbook back into the data format."""
    book = load_workbook(source)
    business_type = detect_type(book)
    word = LINE_WORD[business_type]
    lines_key = model.LINES_KEY[business_type]
    data = model.empty_data(business_type)

    def line_name(text, default_prefix: str) -> str:
        text = str(text or "").strip()
        if "·" in text and text.startswith(default_prefix):
            return text.split("·", 1)[1].strip()
        return "" if text.startswith(default_prefix + " ") and text[len(default_prefix) + 1:].isdigit() else text

    # 2026
    sheet = book["2026"]
    for i in range(model.MAX_2026_LINES):
        row = FIRST_2026_LINE_ROW + i
        line = {"nome": line_name(sheet[f"A{row}"].value, word), "realizado": _plain(sheet[f"B{row}"].value),
                "fecho": _plain(sheet[f"C{row}"].value), "estado": sheet[f"F{row}"].value,
                "pendencia": sheet[f"G{row}"].value}
        if line["nome"] or line["realizado"] or line["fecho"]:
            data["ano_2026"][lines_key].append(line)
    for key in data["ano_2026"]["linhas"]:
        row = ROWS_2026[key]
        line = data["ano_2026"]["linhas"][key]
        for column_key, column in COLUMNS_2026.items():
            line[column_key] = _plain(sheet[f"{column}{row}"].value)
        line["estado"] = sheet[f"F{row}"].value
        line["pendencia"] = sheet[f"G{row}"].value

    # Pressupostos
    sheet = book["Pressupostos"]
    data["empresa"] = sheet["B6"].value or ""
    for key, (cell, _) in {**ASSUMPTION_CELLS["common"], **ASSUMPTION_CELLS[business_type]}.items():
        data["pressupostos"][key] = _plain(sheet[cell].value)

    # Ponte de receita
    sheet = book["Ponte de receita"]
    for key, row in BRIDGE_ROW.items():
        line = data["ponte"][key]
        if key != "novos":
            line["valor"] = _plain(sheet[f"B{row}"].value)
        line["tipo"] = sheet[f"C{row}"].value
        line["como_sabemos"] = sheet[f"D{row}"].value
    for key, cell in FUNNEL_CELLS.items():
        data["ponte"][key] = _plain(sheet[cell].value)

    # Plano de estrutura
    sheet = book["Plano de estrutura"]
    for i in range(model.MAX_STRUCTURE_LINES):
        row = STRUCTURE_FIRST_ROW + i
        line = {key: _plain(sheet[f"{column}{row}"].value) for key, column in STRUCTURE_COLUMNS.items()}
        if any(value is not None for value in line.values()):
            data["estrutura"].append(line)

    # Orçamento
    sheet = book["Orçamento"]
    layout = BUDGET[business_type]
    for i in range(model.MAX_BUDGET_LINES):
        row = layout["lines_first_row"] + i
        series = [_plain(sheet[f"{column}{row}"].value) for column in MONTH_COLUMNS]
        name = line_name(sheet[f"A{row}"].value, word)
        if business_type == "servicos":
            line = {"nome": name, "margem": _plain(sheet[f"B{row}"].value), "receita": series}
        else:
            line = {"nome": name, "preco": _plain(sheet[f"B{row}"].value),
                    "custo_unitario": _plain(sheet[f"B{layout['unit_cost_first_row'] + i}"].value), "unidades": series}
        if name or any(model.num(v) for v in series):
            data["orcamento"][lines_key].append(line)

    def read_monthly(row: int) -> dict:
        overrides = [_plain(sheet[f"{column}{row}"].value) for column in MONTH_COLUMNS]
        return {"mensal": _plain(sheet[f"B{row}"].value),
                "por_mes": overrides if any(v is not None for v in overrides) else None}

    for i, (key, _) in enumerate(model.STRUCTURE_COSTS[business_type]):
        data["orcamento"]["custos_estrutura"][key] = read_monthly(layout["structure_first_row"] + i)
    data["orcamento"]["amortizacoes"] = read_monthly(layout["amortizacoes"])
    data["orcamento"]["juros"] = read_monthly(layout["juros"])

    # Tesouraria
    sheet = book["Tesouraria"]
    for key, row in TREASURY_INPUT_ROWS.items():
        data["tesouraria"][key] = [_plain(sheet[f"{column}{row}"].value) for column in MONTH_COLUMNS]

    # Cenário adverso
    sheet = book["Cenário adverso"]
    for key, cell in ADVERSE_TEXT_CELLS.items():
        data["adverso"][key] = sheet[cell].value
    return data
