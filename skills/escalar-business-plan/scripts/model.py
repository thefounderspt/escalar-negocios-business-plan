"""Financial model of the Escalar Negocios Business Plan 2027.

Mirrors, formula by formula, the two source workbooks (services and industry).
Standard library only. The data file keeps Portuguese keys because they follow
the labels of the workbook sheets.
"""

from __future__ import annotations

MONTHS = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
TYPES = ("servicos", "industria")
# Key of the list of revenue lines, in the 2026 sheet and in the budget.
LINES_KEY = {"servicos": "ofertas", "industria": "produtos"}

MAX_2026_LINES = 4
MAX_BUDGET_LINES = 5
MAX_STRUCTURE_LINES = 12

# Structure cost lines of the Orçamento sheet, in sheet order: (key, label).
STRUCTURE_COSTS = {
    "servicos": [
        ("equipa", "Equipa atual (salários e encargos)"),
        ("instalacoes", "Instalações"),
        ("software", "Software e tecnologia"),
        ("marketing", "Marketing e comercial"),
        ("servicos_externos", "Serviços externos (contabilidade, jurídico)"),
        ("outros", "Outros custos fixos"),
    ],
    "industria": [
        ("equipa_producao", "Equipa de produção (salários e encargos)"),
        ("equipa_gestao", "Equipa de gestão e administrativa"),
        ("instalacoes", "Instalações e rendas"),
        ("energia", "Energia (parte fixa)"),
        ("manutencao", "Manutenção"),
        ("software", "Software e tecnologia"),
        ("marketing", "Marketing e comercial"),
        ("servicos_externos", "Serviços externos (contabilidade, jurídico)"),
        ("outros", "Outros custos fixos"),
    ],
}

# Lines of the 2026 sheet, in sheet order: (key, label). The last three depend on the type.
LINES_2026_COMMON = [
    ("receita", "Receita total"),
    ("margem_bruta", "Margem bruta"),
    ("custos_fixos", "Custos fixos (inclui equipa e remuneração dos sócios)"),
    ("custo_equipa", "dos quais: custo total da equipa (sem sócios)"),
    ("resultado_liquido", "Resultado líquido estimado"),
    ("disponibilidades", "Disponibilidades (dinheiro em bancos)"),
    ("a_receber", "Valores a receber de clientes"),
    ("a_pagar", "Valores a pagar a fornecedores"),
    ("divida", "Dívida bancária total"),
    ("prestacoes_divida", "Prestações mensais da dívida"),
    ("clientes_ativos", "Clientes ativos"),
    ("clientes_novos", "Clientes novos no ano"),
    ("clientes_perdidos", "Clientes perdidos no ano"),
    ("peso_3_maiores", "Peso dos 3 maiores clientes na receita"),
    ("remuneracao_socios", "Remuneração pelo trabalho"),
    ("dividendos", "Dividendos recebidos"),
    ("entradas_socios", "Entradas de dinheiro dos sócios na empresa"),
    ("horas_fundador", "Horas semanais dedicadas à empresa"),
    ("funcoes_fundador", "Funções que continuam dependentes do fundador"),
]
LINES_2026_TYPE = {
    "servicos": [
        ("pessoas_faturaveis", "Pessoas faturáveis na equipa"),
        ("horas_faturaveis_mes", "Horas faturáveis disponíveis por mês (equipa toda)"),
        ("ocupacao_media", "Taxa de ocupação média (horas vendidas ÷ disponíveis)"),
    ],
    "industria": [
        ("existencias", "Existências (stock) a 31 de dezembro"),
        ("capacidade_instalada", "Capacidade instalada (unidades equivalentes por mês)"),
        ("utilizacao_media", "Utilização média da capacidade"),
    ],
}
# Line of the 2026 sheet that feeds the starting capacity of 2027.
CAPACITY_SOURCE_2026 = {"servicos": "horas_faturaveis_mes", "industria": "capacidade_instalada"}

BRIDGE_ROWS = [
    ("base", "Base de receita que esperamos manter"),
    ("perdas", "(-) Perdas e reduções previstas"),
    ("expansao", "(+) Expansão nos clientes atuais"),
    ("preco", "(+) Efeito das alterações de preço"),
    ("novos", "(+) Receita de novos clientes"),
]

TREASURY_INPUTS = [
    ("financiamento", "Novo financiamento bancário"),
    ("entradas_socios", "Entradas de dinheiro dos sócios"),
    ("amortizacao_divida", "Amortização de capital da dívida"),
    ("impostos", "Impostos pagos (IRC de 2026, pagamentos por conta)"),
    ("investimentos", "Investimentos"),
]


def num(value) -> float:
    """Blank cells count as zero, as they do in the workbook formulas."""
    if isinstance(value, bool):
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    return 0.0


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def twelve(values) -> list[float]:
    values = list(values or [])
    return [num(values[i]) if i < len(values) else 0.0 for i in range(12)]


def monthly(entry) -> list[float]:
    """A monthly cost line: one value for every month, with optional overrides by month."""
    if is_number(entry):
        return [float(entry)] * 12
    entry = entry or {}
    base = num(entry.get("mensal"))
    overrides = list(entry.get("por_mes") or [])
    return [float(overrides[i]) if i < len(overrides) and is_number(overrides[i]) else base for i in range(12)]


def ratio(a: float, b: float) -> float:
    return 0.0 if b == 0 else a / b


def empty_data(business_type: str, company: str = "") -> dict:
    """Skeleton of the data file, with every value still unknown."""
    if business_type not in TYPES:
        raise ValueError("O tipo tem de ser 'servicos' ou 'industria'.")
    line = lambda: {"realizado": None, "fecho": None, "meta": None, "estado": None, "pendencia": None}
    lines_2026 = {key: line() for key, _ in LINES_2026_COMMON + LINES_2026_TYPE[business_type]}
    assumptions = {
        "tesouraria_inicial": None, "reserva_minima": None, "prazo_recebimento": None, "prazo_pagamento": None,
        "remuneracao_socios_mensal": None, "dividendos_pretendidos": None, "mes_dividendos": None,
        "taxa_irc": None, "limite_mensal_estrutura": None, "limite_investimento": None,
    }
    if business_type == "servicos":
        assumptions.update({"preco_medio_hora": None, "horas_faturaveis_inicio": None, "ocupacao_maxima": None})
        budget_lines = {"ofertas": []}
    else:
        assumptions.update({"capacidade_inicio": None, "utilizacao_maxima": None, "stock_meses": None})
        budget_lines = {"produtos": []}
    assumptions.update({"adverso_vendas": None, "adverso_margem": None, "adverso_atraso": None})
    budget = dict(budget_lines)
    budget["custos_estrutura"] = {key: {"mensal": None, "por_mes": None} for key, _ in STRUCTURE_COSTS[business_type]}
    budget["amortizacoes"] = {"mensal": None, "por_mes": None}
    budget["juros"] = {"mensal": None, "por_mes": None}
    return {
        "tipo": business_type,
        "empresa": company,
        "ano_2026": {LINES_KEY[business_type]: [], "linhas": lines_2026},
        "pressupostos": assumptions,
        "ponte": {
            **{key: {"valor": None, "tipo": None, "como_sabemos": None} for key, _ in BRIDGE_ROWS if key != "novos"},
            "novos": {"tipo": None, "como_sabemos": None},
            "novos_clientes": None, "receita_media_novo_cliente": None, "fator_entrada": None, "taxa_fecho": None,
        },
        "estrutura": [],
        "orcamento": budget,
        "tesouraria": {key: [None] * 12 for key, _ in TREASURY_INPUTS},
        "adverso": {"sinal": None, "decisao": None, "quem_decide": None},
    }


def validate(data: dict) -> list[str]:
    """Problems that stop the model from being built. Unknown values are allowed."""
    problems: list[str] = []
    business_type = data.get("tipo")
    if business_type not in TYPES:
        return ["O campo 'tipo' tem de ser 'servicos' ou 'industria'."]
    budget_key = LINES_KEY[business_type]
    if len(data.get("ano_2026", {}).get(budget_key) or []) > MAX_2026_LINES:
        problems.append(f"A folha 2026 aceita no máximo {MAX_2026_LINES} ofertas ou produtos.")
    if len(data.get("orcamento", {}).get(budget_key) or []) > MAX_BUDGET_LINES:
        problems.append(f"O orçamento aceita no máximo {MAX_BUDGET_LINES} ofertas ou produtos.")
    if len(data.get("estrutura") or []) > MAX_STRUCTURE_LINES:
        problems.append(f"O plano de estrutura aceita no máximo {MAX_STRUCTURE_LINES} linhas.")
    assumptions = data.get("pressupostos") or {}
    for key in ("prazo_recebimento", "prazo_pagamento", "adverso_atraso"):
        value = assumptions.get(key)
        if value is not None and (not is_number(value) or value < 0 or value > 3 or int(value) != value):
            problems.append(f"'{key}' tem de ser um número inteiro de meses entre 0 e 3.")
    month = assumptions.get("mes_dividendos")
    if month is not None and (not is_number(month) or month < 1 or month > 12 or int(month) != month):
        problems.append("'mes_dividendos' tem de ser um mês entre 1 e 12.")
    for index, line in enumerate(data.get("estrutura") or [], start=1):
        month = line.get("mes")
        if month is not None and (not is_number(month) or month < 1 or int(month) != month):
            problems.append(f"Plano de estrutura, linha {index}: o mês de entrada tem de ser um inteiro a partir de 1.")
    return problems


def compute(data: dict) -> dict:
    """Every result of the workbook, computed from the data file."""
    business_type = data["tipo"]
    year = data.get("ano_2026") or {}
    lines = year.get("linhas") or {}
    assumptions = data.get("pressupostos") or {}
    budget = data.get("orcamento") or {}

    def line_2026(key: str, column: str = "fecho"):
        return (lines.get(key) or {}).get(column)

    # Sheet 2026
    offers_2026 = list(year.get(LINES_KEY[business_type]) or [])
    revenue_2026 = {
        "realizado": sum(num(o.get("realizado")) for o in offers_2026),
        "fecho": sum(num(o.get("fecho")) for o in offers_2026),
        "meta": num(line_2026("receita", "meta")),
    }
    gross_2026 = {c: num(line_2026("margem_bruta", c)) for c in ("realizado", "fecho", "meta")}
    fixed_2026 = {c: num(line_2026("custos_fixos", c)) for c in ("realizado", "fecho", "meta")}
    result_2026 = {
        "receita": revenue_2026,
        "margem_bruta": gross_2026,
        "margem_bruta_pct": {c: ratio(gross_2026[c], revenue_2026[c]) for c in gross_2026},
        "resultado_operacional": {c: gross_2026[c] - fixed_2026[c] for c in gross_2026},
        "resultado_liquido": {c: num(line_2026("resultado_liquido", c)) for c in ("realizado", "fecho", "meta")},
    }

    # Sheet Pressupostos
    opening_cash = assumptions.get("tesouraria_inicial")
    opening_cash = num(line_2026("disponibilidades")) if opening_cash is None else num(opening_cash)
    reserve = num(assumptions.get("reserva_minima"))
    receipt_lag = int(num(assumptions.get("prazo_recebimento")))
    payment_lag = int(num(assumptions.get("prazo_pagamento")))
    partners_pay = num(assumptions.get("remuneracao_socios_mensal"))
    dividends_wanted = num(assumptions.get("dividendos_pretendidos"))
    dividends_month = assumptions.get("mes_dividendos")
    tax_rate = num(assumptions.get("taxa_irc"))
    start_capacity_key = "horas_faturaveis_inicio" if business_type == "servicos" else "capacidade_inicio"
    start_capacity = assumptions.get(start_capacity_key)
    if start_capacity is None:
        start_capacity = line_2026(CAPACITY_SOURCE_2026[business_type])
    start_capacity = num(start_capacity)
    max_use_key = "ocupacao_maxima" if business_type == "servicos" else "utilizacao_maxima"
    max_use = num(assumptions.get(max_use_key))

    # Sheet Plano de estrutura
    structure = []
    reinforcement = [0.0] * 12
    added_capacity = [0.0] * 12
    for line in list(data.get("estrutura") or []):
        units = max(0.0, num(line.get("necessario")) - num(line.get("hoje")))
        entry = line.get("mes")
        cost = [units * num(line.get("custo_mensal")) if is_number(entry) and m >= entry else 0.0 for m in range(1, 13)]
        for m in range(12):
            reinforcement[m] += cost[m]
            if is_number(entry) and entry <= m + 1:
                added_capacity[m] += units * num(line.get("capacidade"))
        structure.append({**line, "unidades": units, "custo_mensal_plano": cost, "custo_2027": sum(cost)})

    # Sheet Orçamento
    revenue_lines = []
    direct_lines = []
    units_total = [0.0] * 12
    if business_type == "servicos":
        for offer in list(budget.get("ofertas") or []):
            revenue = twelve(offer.get("receita"))
            margin = num(offer.get("margem"))
            revenue_lines.append({"nome": offer.get("nome") or "", "margem": margin, "meses": revenue, "total": sum(revenue)})
            direct = [r * (1 - margin) for r in revenue]
            direct_lines.append({"nome": offer.get("nome") or "", "meses": direct, "total": sum(direct)})
    else:
        for product in list(budget.get("produtos") or []):
            units = twelve(product.get("unidades"))
            price = num(product.get("preco"))
            unit_cost = num(product.get("custo_unitario"))
            revenue = [u * price for u in units]
            direct = [u * unit_cost for u in units]
            units_total = [units_total[m] + units[m] for m in range(12)]
            revenue_lines.append({"nome": product.get("nome") or "", "preco": price, "custo_unitario": unit_cost,
                                  "unidades": units, "unidades_total": sum(units), "meses": revenue, "total": sum(revenue)})
            direct_lines.append({"nome": product.get("nome") or "", "meses": direct, "total": sum(direct)})
    revenue = [sum(l["meses"][m] for l in revenue_lines) for m in range(12)]
    direct = [sum(l["meses"][m] for l in direct_lines) for m in range(12)]
    gross = [revenue[m] - direct[m] for m in range(12)]
    gross_pct = [ratio(gross[m], revenue[m]) for m in range(12)]

    if business_type == "servicos":
        hour_price = num(assumptions.get("preco_medio_hora"))
        needed = [ratio(revenue[m], hour_price) for m in range(12)]
    else:
        needed = list(units_total)
    available = [start_capacity + added_capacity[m] for m in range(12)]
    use = [ratio(needed[m], available[m]) for m in range(12)]

    cost_entries = budget.get("custos_estrutura") or {}
    structure_lines = [{"chave": key, "nome": label, "meses": monthly(cost_entries.get(key))}
                       for key, label in STRUCTURE_COSTS[business_type]]
    for line in structure_lines:
        line["total"] = sum(line["meses"])
    partners = [partners_pay] * 12
    structure_total = [sum(l["meses"][m] for l in structure_lines) + reinforcement[m] + partners[m] for m in range(12)]
    ebitda = [gross[m] - structure_total[m] for m in range(12)]
    depreciation = monthly(budget.get("amortizacoes"))
    operating = [ebitda[m] - depreciation[m] for m in range(12)]
    interest = monthly(budget.get("juros"))
    before_tax = [operating[m] - interest[m] for m in range(12)]
    tax_year = max(0.0, sum(before_tax)) * tax_rate
    tax = [tax_year / 12] * 12
    net = [before_tax[m] - tax[m] for m in range(12)]
    net_pct = [ratio(net[m], revenue[m]) for m in range(12)]

    budget_result = {
        "receita_linhas": revenue_lines, "receita": revenue, "receita_total": sum(revenue),
        "custos_diretos_linhas": direct_lines, "custos_diretos": direct, "custos_diretos_total": sum(direct),
        "margem_bruta": gross, "margem_bruta_total": sum(revenue) - sum(direct),
        "margem_bruta_pct": gross_pct, "margem_bruta_pct_total": ratio(sum(revenue) - sum(direct), sum(revenue)),
        "capacidade_necessaria": needed, "capacidade_disponivel": available,
        "utilizacao": use, "utilizacao_maxima": max(use),
        "estrutura_linhas": structure_lines, "reforcos": reinforcement, "remuneracao_socios": partners,
        "estrutura": structure_total, "estrutura_total": sum(structure_total),
        "ebitda": ebitda, "ebitda_total": sum(revenue) - sum(direct) - sum(structure_total),
        "amortizacoes": depreciation, "resultado_operacional": operating,
        "juros": interest, "resultado_antes_impostos": before_tax, "irc": tax, "irc_total": tax_year,
        "resultado_liquido": net, "margem_liquida_pct": net_pct,
    }
    budget_result["resultado_operacional_total"] = budget_result["ebitda_total"] - sum(depreciation)
    budget_result["resultado_antes_impostos_total"] = budget_result["resultado_operacional_total"] - sum(interest)
    budget_result["resultado_liquido_total"] = budget_result["resultado_antes_impostos_total"] - tax_year
    budget_result["margem_liquida_pct_total"] = ratio(budget_result["resultado_liquido_total"], sum(revenue))
    if business_type == "industria":
        budget_result["unidades"] = units_total
        budget_result["unidades_total"] = sum(units_total)

    # Sheet Tesouraria
    receivable_2026 = num(line_2026("a_receber"))
    payable_2026 = num(line_2026("a_pagar"))

    def lagged(series: list[float], lag: int, opening_balance: float) -> list[float]:
        out = []
        for m in range(1, 13):
            if m > lag:
                out.append(series[m - lag - 1])
            else:
                out.append(opening_balance / lag if lag > 0 else 0.0)
        return out

    treasury = data.get("tesouraria") or {}
    loans = twelve(treasury.get("financiamento"))
    partner_inflows = twelve(treasury.get("entradas_socios"))
    debt_repayment = twelve(treasury.get("amortizacao_divida"))
    taxes_paid = twelve(treasury.get("impostos"))
    investments = twelve(treasury.get("investimentos"))
    receipts = lagged(revenue, receipt_lag, receivable_2026)
    supplier_payments = lagged(direct, payment_lag, payable_2026)
    dividends = [dividends_wanted if is_number(dividends_month) and m == dividends_month else 0.0 for m in range(1, 13)]
    inflows = [receipts[m] + loans[m] + partner_inflows[m] for m in range(12)]
    stock = None
    stock_increase = [0.0] * 12
    if business_type == "industria":
        stock_months = num(assumptions.get("stock_meses"))
        stock = [direct[m] * stock_months for m in range(12)]
        previous = num(line_2026("existencias"))
        for m in range(12):
            stock_increase[m] = stock[m] - previous
            previous = stock[m]
    outflows = [supplier_payments[m] + structure_total[m] + interest[m] + debt_repayment[m] + taxes_paid[m]
                + investments[m] + stock_increase[m] + dividends[m] for m in range(12)]
    flow = [inflows[m] - outflows[m] for m in range(12)]
    opening = []
    closing = []
    balance = opening_cash
    for m in range(12):
        opening.append(balance)
        balance = balance + flow[m]
        closing.append(balance)
    slack = [closing[m] - reserve for m in range(12)]
    alerts = ["Abaixo" if slack[m] < 0 else "OK" for m in range(12)]
    treasury_result = {
        "saldo_inicial": opening, "recebimentos": receipts, "financiamento": loans, "entradas_socios": partner_inflows,
        "entradas": inflows, "pagamentos_fornecedores": supplier_payments, "estrutura": structure_total,
        "juros": interest, "amortizacao_divida": debt_repayment, "impostos": taxes_paid, "investimentos": investments,
        "dividendos": dividends, "saidas": outflows, "fluxo": flow, "saldo_final": closing,
        "reserva_minima": reserve, "folga": slack, "alerta": alerts,
        "saldo_minimo": min(closing), "mes_maior_pressao": MONTHS[closing.index(min(closing))],
        "meses_abaixo": alerts.count("Abaixo"),
    }
    if business_type == "industria":
        treasury_result["existencias"] = stock
        treasury_result["aumento_stock"] = stock_increase

    # Sheet Cenário adverso
    sales_shock = num(assumptions.get("adverso_vendas"))
    margin_shock = num(assumptions.get("adverso_margem"))
    extra_lag = int(num(assumptions.get("adverso_atraso")))
    adverse_revenue = [revenue[m] * (1 + sales_shock) for m in range(12)]
    adverse_pct = [max(0.0, gross_pct[m] + margin_shock) for m in range(12)]
    adverse_gross = [adverse_revenue[m] * adverse_pct[m] for m in range(12)]
    adverse_direct = [adverse_revenue[m] - adverse_gross[m] for m in range(12)]
    adverse_ebitda = [adverse_gross[m] - structure_total[m] for m in range(12)]
    adverse_operating = [adverse_ebitda[m] - depreciation[m] for m in range(12)]
    adverse_lag = min(3, receipt_lag + extra_lag)
    adverse_receipts = lagged(adverse_revenue, adverse_lag, receivable_2026)
    adverse_payments = lagged(adverse_direct, payment_lag, payable_2026)
    other = [loans[m] + partner_inflows[m] - structure_total[m] - interest[m] - debt_repayment[m] - taxes_paid[m]
             - investments[m] - dividends[m] - stock_increase[m] for m in range(12)]
    adverse_closing = []
    balance = opening_cash
    for m in range(12):
        balance = balance + adverse_receipts[m] - adverse_payments[m] + other[m]
        adverse_closing.append(balance)
    adverse_alerts = ["Abaixo" if adverse_closing[m] < reserve else "OK" for m in range(12)]
    adverse = data.get("adverso") or {}
    adverse_result = {
        "receita": adverse_revenue, "receita_total": sum(adverse_revenue),
        "margem_bruta_pct": adverse_pct, "margem_bruta": adverse_gross, "margem_bruta_total": sum(adverse_gross),
        "margem_bruta_pct_total": ratio(sum(adverse_gross), sum(adverse_revenue)),
        "custos_diretos": adverse_direct, "ebitda": adverse_ebitda, "ebitda_total": sum(adverse_ebitda),
        "resultado_operacional": adverse_operating, "resultado_operacional_total": sum(adverse_operating),
        "recebimentos": adverse_receipts, "pagamentos": adverse_payments, "restantes": other,
        "saldo_final": adverse_closing, "alerta": adverse_alerts,
        "saldo_minimo": min(adverse_closing), "mes_maior_pressao": MONTHS[adverse_closing.index(min(adverse_closing))],
        "meses_abaixo": adverse_alerts.count("Abaixo"),
        "sinal": adverse.get("sinal"), "decisao": adverse.get("decisao"), "quem_decide": adverse.get("quem_decide"),
    }

    # Sheet Ponte de receita
    bridge = data.get("ponte") or {}
    new_clients = num(bridge.get("novos_clientes"))
    close_rate = num(bridge.get("taxa_fecho"))
    new_revenue = new_clients * num(bridge.get("receita_media_novo_cliente")) * num(bridge.get("fator_entrada"))
    values = {key: num((bridge.get(key) or {}).get("valor")) for key in ("base", "perdas", "expansao", "preco")}
    values["novos"] = new_revenue
    forecast = values["base"] - values["perdas"] + values["expansao"] + values["preco"] + values["novos"]
    contracted = sum(values[key] for key, _ in BRIDGE_ROWS if (bridge.get(key) or {}).get("tipo") == "Contratado")
    opportunities = ratio(new_clients, close_rate)
    difference = budget_result["receita_total"] - forecast
    bridge_result = {
        "receita_2026": revenue_2026["fecho"], "valores": values, "receita_prevista": forecast,
        "crescimento": 0.0 if revenue_2026["fecho"] == 0 else forecast / revenue_2026["fecho"] - 1,
        "peso_contratado": ratio(contracted, forecast),
        "receita_novos_clientes": new_revenue, "oportunidades_ano": opportunities, "oportunidades_mes": opportunities / 12,
        "receita_orcamento": budget_result["receita_total"], "diferenca": difference,
        "estado": "Coerente" if abs(difference) <= 0.02 * forecast else "Rever: a ponte e o orçamento não batem",
    }

    # Sheet Resumo
    net_total = budget_result["resultado_liquido_total"]
    dividend_limit = max(0.0, min(net_total, closing[-1] + sum(dividends) - reserve))
    highest_structure = max(structure_total)
    structure_limit = num(assumptions.get("limite_mensal_estrutura"))
    investment_limit = num(assumptions.get("limite_investimento"))
    use_word = "Equipa" if business_type == "servicos" else "Produção"
    summary = {
        "receita_2026": revenue_2026["fecho"], "receita_2027": budget_result["receita_total"],
        "leitura_receita": "" if revenue_2026["fecho"] == 0 else
            pct(budget_result["receita_total"] / revenue_2026["fecho"] - 1) + " face a 2026",
        "margem_bruta_pct_2026": result_2026["margem_bruta_pct"]["fecho"],
        "margem_bruta_pct_2027": budget_result["margem_bruta_pct_total"],
        "leitura_margem": "Rever: a margem desce, ver mix e preços"
            if budget_result["margem_bruta_pct_total"] < result_2026["margem_bruta_pct"]["fecho"]
            else "A margem mantém-se ou melhora",
        "remuneracao_socios_2026": num(line_2026("remuneracao_socios")),
        "remuneracao_socios_2027": sum(partners),
        "leitura_socios": "Incluída nos custos: o lucro já paga o trabalho dos sócios",
        "resultado_operacional_2026": result_2026["resultado_operacional"]["fecho"],
        "resultado_operacional_2027": budget_result["resultado_operacional_total"],
        "leitura_resultado_operacional": "Prejuízo operacional: o plano não se paga"
            if budget_result["resultado_operacional_total"] < 0 else "",
        "resultado_liquido_2026": result_2026["resultado_liquido"]["fecho"],
        "resultado_liquido_2027": net_total,
        "leitura_resultado_liquido": "Fatura mais e ganha menos do que em 2026"
            if net_total < result_2026["resultado_liquido"]["fecho"] else "",
        "margem_liquida_pct_2026": ratio(result_2026["resultado_liquido"]["fecho"], revenue_2026["fecho"]),
        "margem_liquida_pct_2027": budget_result["margem_liquida_pct_total"],
        "tesouraria_fim_2026": num(line_2026("disponibilidades")),
        "tesouraria_fim_2027": closing[-1],
        "tesouraria_minima": min(closing),
        "leitura_tesouraria": f"Abaixo da reserva mínima de {integer(reserve)} €" if min(closing) < reserve
            else "Acima da reserva mínima",
        "mes_maior_pressao": treasury_result["mes_maior_pressao"],
        "meses_abaixo_reserva": treasury_result["meses_abaixo"],
        "dividendos_2026": num(line_2026("dividendos")),
        "dividendos_pretendidos": dividends_wanted,
        "limite_dividendos": dividend_limit,
        "leitura_dividendos": "O menor entre o resultado líquido e a tesouraria acima da reserva",
        "verificacao_dividendos": "Compatível" if dividends_wanted <= dividend_limit else "Rever: excede o limite",
        "maior_custo_estrutura": highest_structure,
        "leitura_estrutura": "Ultrapassa o limite mensal definido" if highest_structure > structure_limit
            else "Dentro do limite mensal",
        "investimento_total": sum(investments),
        "leitura_investimento": "Ultrapassa o limite de investimento" if sum(investments) > investment_limit
            else "Dentro do limite de investimento",
        "ponte_e_orcamento": bridge_result["estado"],
        "adverso_resultado_operacional": adverse_result["resultado_operacional_total"],
        "adverso_tesouraria_minima": adverse_result["saldo_minimo"],
        "leitura_adverso": "Num ano pior, a tesouraria fica abaixo da reserva" if adverse_result["saldo_minimo"] < reserve
            else "Aguenta o cenário adverso",
        "utilizacao_maxima": budget_result["utilizacao_maxima"],
        "leitura_capacidade": f"{use_word} acima do limite saudável: rever o plano de estrutura"
            if budget_result["utilizacao_maxima"] > max_use else "Dentro do limite saudável",
        "mes_maior_utilizacao": MONTHS[use.index(max(use))],
    }
    if business_type == "industria":
        stock_2026 = num(line_2026("existencias"))
        summary["stock_2026"] = stock_2026
        summary["stock_2027"] = stock[-1]
        summary["leitura_stock"] = "Mais dinheiro preso em stock do que em 2026" if stock[-1] > stock_2026 else ""

    return {
        "tipo": business_type, "empresa": data.get("empresa") or "",
        "ano_2026": result_2026, "estrutura": structure, "estrutura_total_2027": sum(reinforcement),
        "orcamento": budget_result, "tesouraria": treasury_result, "adverso": adverse_result,
        "ponte": bridge_result, "resumo": summary,
        "pressupostos": {"tesouraria_inicial": opening_cash, "reserva_minima": reserve,
                         "capacidade_inicio": start_capacity, "utilizacao_maxima": max_use},
    }


def pending_items(data: dict) -> list[dict]:
    """Every 2026 value marked "Não sei", with its owner and deadline when recorded."""
    business_type = data["tipo"]
    labels = dict(LINES_2026_COMMON + LINES_2026_TYPE[business_type])
    out = []
    for key, line in ((data.get("ano_2026") or {}).get("linhas") or {}).items():
        if (line or {}).get("estado") == "Não sei":
            out.append({"dado": labels.get(key, key), "pendencia": line.get("pendencia") or ""})
    return out


def alerts(results: dict) -> list[str]:
    """The readings of the Resumo sheet that ask for a decision."""
    summary = results["resumo"]
    checks = [
        ("leitura_margem", "Rever"), ("leitura_resultado_operacional", "Prejuízo"),
        ("leitura_resultado_liquido", "Fatura"), ("leitura_tesouraria", "Abaixo"),
        ("verificacao_dividendos", "Rever"), ("leitura_estrutura", "Ultrapassa"),
        ("leitura_investimento", "Ultrapassa"), ("ponte_e_orcamento", "Rever"),
        ("leitura_adverso", "Num ano pior"), ("leitura_capacidade", "acima"), ("leitura_stock", "Mais"),
    ]
    return [summary[key] for key, marker in checks if marker in (summary.get(key) or "")]


# Number formats that follow the workbook: space for thousands, negatives in parentheses, zero as "-".

def integer(value: float) -> str:
    return f"{abs(round(value)):,}".replace(",", " ")


def euro(value) -> str:
    if value is None:
        return ""
    if round(value) == 0:
        return "-"
    text = integer(value) + " €"
    return f"({text})" if value < 0 else text


def count(value, decimals: int = 0) -> str:
    if value is None:
        return ""
    if round(value, decimals) == 0:
        return "-"
    text = f"{abs(value):,.{decimals}f}".replace(",", " ").replace(".", ",")
    return f"({text})" if value < 0 else text


def pct(value) -> str:
    if value is None:
        return ""
    text = f"{abs(value) * 100:.1f}".replace(".", ",") + "%"
    return f"({text})" if value < 0 else text
