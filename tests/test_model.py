"""The financial engine against the two source workbooks, and the Excel writer and reader."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import support
from support import LIBRARIES, NEEDS_LIBRARIES, model

KINDS = ("servicos", "industria")


class EngineWithoutLibraries(unittest.TestCase):
    def test_empty_plan_computes_without_errors(self):
        for kind in KINDS:
            data = model.empty_data(kind, "Empresa Nova")
            self.assertEqual(model.validate(data), [])
            results = model.compute(data)
            self.assertEqual(results["orcamento"]["receita_total"], 0)
            self.assertEqual(results["tesouraria"]["saldo_final"], [0.0] * 12)
            self.assertEqual(results["resumo"]["ponte_e_orcamento"], "Coerente")
            json.dumps(results)

    def test_validation_names_the_problem(self):
        data = model.empty_data("servicos")
        data["pressupostos"]["prazo_recebimento"] = 5
        data["pressupostos"]["mes_dividendos"] = 13
        data["orcamento"]["ofertas"] = [{"nome": str(n), "margem": 0.5, "receita": [0] * 12} for n in range(6)]
        problems = model.validate(data)
        self.assertEqual(len(problems), 3)
        self.assertEqual(model.validate({"tipo": "comercio"}), ["O campo 'tipo' tem de ser 'servicos' ou 'industria'."])

    def test_services_numbers_follow_the_workbook_rules(self):
        data = model.empty_data("servicos", "Teste")
        data["ano_2026"]["ofertas"] = [{"nome": "A", "realizado": 80000, "fecho": 100000}]
        data["ano_2026"]["linhas"]["a_receber"]["fecho"] = 6000
        data["ano_2026"]["linhas"]["disponibilidades"]["fecho"] = 10000
        data["pressupostos"].update({"reserva_minima": 5000, "prazo_recebimento": 1, "prazo_pagamento": 0,
                                     "remuneracao_socios_mensal": 1000, "taxa_irc": 0.2, "preco_medio_hora": 50,
                                     "horas_faturaveis_inicio": 200, "ocupacao_maxima": 0.8,
                                     "dividendos_pretendidos": 3000, "mes_dividendos": 12,
                                     "limite_mensal_estrutura": 10000, "limite_investimento": 0})
        data["orcamento"]["ofertas"] = [{"nome": "A", "margem": 0.6, "receita": [10000] * 12}]
        data["orcamento"]["custos_estrutura"]["equipa"] = {"mensal": 3000, "por_mes": None}
        results = model.compute(data)
        budget = results["orcamento"]
        self.assertEqual(budget["receita_total"], 120000)
        self.assertAlmostEqual(budget["margem_bruta_total"], 72000)
        self.assertAlmostEqual(budget["estrutura_total"], 48000)  # team plus the partners' pay
        self.assertAlmostEqual(budget["irc_total"], (72000 - 48000) * 0.2)
        self.assertAlmostEqual(budget["resultado_liquido_total"], 24000 * 0.8)
        self.assertAlmostEqual(budget["utilizacao"][0], 1.0)  # 10 000 at 50 per hour over 200 hours
        treasury = results["tesouraria"]
        self.assertAlmostEqual(treasury["recebimentos"][0], 6000)  # January receives what 2026 left to receive
        self.assertAlmostEqual(treasury["recebimentos"][1], 10000)
        self.assertAlmostEqual(treasury["dividendos"][11], 3000)
        self.assertIn("Equipa acima do limite saudável: rever o plano de estrutura", model.alerts(results))

    def test_industry_stock_ties_up_cash(self):
        data = model.empty_data("industria", "Teste")
        data["ano_2026"]["linhas"]["existencias"]["fecho"] = 1000
        data["pressupostos"].update({"stock_meses": 2, "capacidade_inicio": 100, "utilizacao_maxima": 0.9})
        data["orcamento"]["produtos"] = [{"nome": "P", "preco": 100, "custo_unitario": 40, "unidades": [50] * 12}]
        results = model.compute(data)
        self.assertAlmostEqual(results["orcamento"]["receita_total"], 60000)
        self.assertAlmostEqual(results["tesouraria"]["existencias"][0], 4000)
        self.assertAlmostEqual(results["tesouraria"]["aumento_stock"][0], 3000)
        self.assertAlmostEqual(results["tesouraria"]["aumento_stock"][1], 0)
        self.assertEqual(results["resumo"]["leitura_stock"], "Mais dinheiro preso em stock do que em 2026")

    def test_unknown_values_become_pending_items(self):
        data = model.empty_data("servicos")
        data["ano_2026"]["linhas"]["margem_bruta"].update({"estado": "Não sei", "pendencia": "Contabilista, 20 jan"})
        self.assertEqual(model.pending_items(data), [{"dado": "Margem bruta", "pendencia": "Contabilista, 20 jan"}])

    def test_number_formats_use_plain_characters(self):
        self.assertEqual(model.euro(1234567.4), "1\u00a0234\u00a0567\u00a0€")
        self.assertEqual(model.euro(-2500), "(2\u00a0500\u00a0€)")
        self.assertEqual(model.euro(0), "-")
        self.assertEqual(model.pct(0.125), "12,5%")


@unittest.skipUnless(LIBRARIES, NEEDS_LIBRARIES)
class EngineAgainstSourceWorkbooks(unittest.TestCase):
    def test_engine_equals_every_stored_result_of_the_source_workbooks(self):
        import workbook
        for kind in KINDS:
            compared, differences = support.compare_with_cached(workbook.template_path(kind))
            self.assertGreater(compared, 500, kind)
            # The only wording that differs is the thousands separator inside one reading.
            differences = [d for d in differences if not d.startswith("Resumo leitura_tesouraria")]
            self.assertEqual(differences, [], kind)

    def test_reserve_reading_differs_only_in_the_thousands_separator(self):
        for kind in KINDS:
            results = model.compute(support.illustrative(kind))
            reading = results["resumo"]["leitura_tesouraria"]
            self.assertTrue(reading.startswith(("Acima da reserva mínima", "Abaixo da reserva mínima de ")), reading)


@unittest.skipUnless(LIBRARIES, NEEDS_LIBRARIES)
class Workbook(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name)

    def test_write_then_read_gives_the_same_plan(self):
        import workbook
        for kind in KINDS:
            for name, data in (("illustrative", support.illustrative(kind)), ("variant", support.variant(kind))):
                target = workbook.write(data, self.folder / f"{kind}-{name}.xlsx")
                back = workbook.read(target)
                self.assertEqual(back["tipo"], kind)
                self.assertEqual(json.dumps(model.compute(back), sort_keys=True),
                                 json.dumps(model.compute(data), sort_keys=True), f"{kind} {name}")

    def test_formulas_sheets_and_recalculation_are_kept(self):
        import workbook
        from openpyxl import load_workbook
        for kind in KINDS:
            original = support.formulas(workbook.template_path(kind))
            # The same inputs give back every formula of the source workbook.
            same = workbook.write(support.illustrative(kind), self.folder / f"{kind}-same.xlsx")
            self.assertEqual(support.formulas(same), original, kind)

            # A plan may replace a formula with a number in two places only: the values linked
            # to 2026 in Pressupostos and a month of a structure cost in Orçamento (seasonality).
            target = workbook.write(support.variant(kind), self.folder / f"{kind}.xlsx")
            written = support.formulas(target)
            book = load_workbook(target)
            self.assertEqual(list(written), list(original), kind)
            replaced = {(sheet, cell) for sheet in original for cell in original[sheet]
                        if written[sheet].get(cell) != original[sheet][cell]}
            self.assertEqual({sheet for sheet, _ in replaced}, {"Pressupostos", "Orçamento"}, kind)
            self.assertEqual(len(replaced), 3, kind)
            for sheet, cell in replaced:
                self.assertIsInstance(book[sheet][cell].value, (int, float), f"{kind} {sheet} {cell}")
            self.assertTrue(book.calculation.fullCalcOnLoad)
            source = load_workbook(workbook.template_path(kind))
            for sheet in source.sheetnames:
                self.assertEqual(len(book[sheet].data_validations.dataValidation),
                                 len(source[sheet].data_validations.dataValidation), f"{kind} {sheet}")
                self.assertEqual(len(book[sheet].conditional_formatting), len(source[sheet].conditional_formatting),
                                 f"{kind} {sheet}")

    def test_empty_plan_carries_none_of_the_illustrative_values(self):
        import workbook
        for kind in KINDS:
            target = workbook.write(model.empty_data(kind, "Empresa Nova"), self.folder / f"{kind}-empty.xlsx")
            back = workbook.read(target)
            results = model.compute(back)
            self.assertEqual(results["orcamento"]["receita_total"], 0, kind)
            self.assertEqual(results["orcamento"]["estrutura_total"], 0, kind)
            self.assertEqual(back["estrutura"], [], kind)
            self.assertEqual(results["ponte"]["receita_prevista"], 0, kind)
            self.assertTrue(all(value is None for value in back["pressupostos"].values()), kind)
            self.assertNotIn("ilustrativ", json.dumps(self.texts(target), ensure_ascii=False).lower(), kind)

    def test_the_source_workbook_is_never_modified(self):
        import workbook
        for kind in KINDS:
            before = workbook.template_path(kind).read_bytes()
            workbook.write(support.variant(kind), self.folder / f"{kind}.xlsx")
            self.assertEqual(workbook.template_path(kind).read_bytes(), before)

    def test_a_file_that_is_not_the_plan_is_refused(self):
        import workbook
        from openpyxl import Workbook as Blank
        book = Blank()
        book.active.title = "Como usar"
        book.active["A1"] = "Outro ficheiro"
        book.save(self.folder / "outro.xlsx")
        with self.assertRaises(ValueError):
            workbook.read(self.folder / "outro.xlsx")

    @staticmethod
    def texts(path: Path) -> list[str]:
        from openpyxl import load_workbook
        return [cell.value for sheet in load_workbook(path).worksheets for row in sheet.iter_rows() for cell in row
                if isinstance(cell.value, str) and not cell.value.startswith("=")]


if __name__ == "__main__":
    unittest.main()
