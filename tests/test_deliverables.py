"""The branded PDF documents and the whole flow a mentee goes through, run for real."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import support
from support import LIBRARIES, NEEDS_LIBRARIES, ROOT, SKILL, load, model

installer = load("installer", "scripts/install.py")
KINDS = ("servicos", "industria")
DELIVERABLES = (
    "Business Plan 2027 - Plano Financeiro.xlsx",
    "Business Plan 2027 - Completo.pdf",
    "Business Plan 2027 - Uma Página.pdf",
    "Business Plan 2027 - Plano de 90 Dias.pdf",
)


@unittest.skipUnless(LIBRARIES, NEEDS_LIBRARIES)
class Documents(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name)

    def source(self, name: str) -> str:
        return (SKILL / "assets" / name).read_text(encoding="utf-8")

    def test_three_documents_are_built_for_both_types(self):
        import pdf
        for kind in KINDS:
            data = support.variant(kind)
            results = model.compute(data)
            complete = pdf.build(self.source("business-plan-completo.md"), self.folder / f"{kind}-c.pdf",
                                 "completo", results, data)
            one_page = pdf.build(self.source("business-plan-uma-pagina.md"), self.folder / f"{kind}-u.pdf",
                                 "uma-pagina", results, data)
            ninety = pdf.build(self.source("plano-90-dias.md"), self.folder / f"{kind}-e.pdf",
                               "execucao", results, data)
            for path in (complete, one_page, ninety):
                self.assertTrue(path.read_bytes().startswith(b"%PDF"), path.name)
            self.assertGreaterEqual(support.pdf_pages(complete), 10, kind)
            self.assertEqual(support.pdf_pages(one_page), 1, kind)
            self.assertGreaterEqual(support.pdf_pages(ninety), 2, kind)

    def test_one_page_plan_stays_on_one_page_with_long_answers(self):
        import pdf
        long_answer = ("Concentrar a equipa comercial nas empresas de serviços entre 10 e 50 pessoas da zona norte, "
                       "com contrato anual, e deixar de responder a pedidos pontuais abaixo de 2 000 euros. ") * 2
        text = self.source("business-plan-uma-pagina.md")
        rows = [line for line in text.splitlines() if line.startswith("| ") and "[" in line]
        self.assertEqual(len(rows), 9)
        for line in rows:
            cells = line.split("|")
            cells[3] = f" {long_answer.strip()} "
            text = text.replace(line, "|".join(cells))
        data = support.illustrative("servicos")
        target = pdf.build(text, self.folder / "longo.pdf", "uma-pagina", model.compute(data), data)
        self.assertEqual(support.pdf_pages(target), 1)

    def test_documents_are_built_without_a_financial_model(self):
        import pdf
        target = pdf.build(self.source("business-plan-completo.md"), self.folder / "sem-modelo.pdf", "completo")
        self.assertGreaterEqual(support.pdf_pages(target), 5)

    def test_typographic_characters_are_replaced_by_plain_ones(self):
        import pdf
        cleaned = pdf.clean("\u201cplano\u201d \u2014 metas \u00abclaras\u00bb\u2026")
        self.assertEqual(cleaned, '"plano" - metas "claras"...')

    def test_a_heading_goes_to_the_next_page_with_its_short_table(self):
        import pdf
        table = "| Prioridade | Resultado pretendido |\n|---|---|\n" + "".join(
            f"| Prioridade {n}, com um texto que ocupa mais do que uma linha na coluna | Resultado {n} |\n"
            for n in range(1, 5))
        blocks = pdf.parse_markdown("## Prioridades e pressupostos\n\n" + table)
        rows = blocks[1][1]
        document = pdf.BrandPDF("Teste")
        document.add_page()
        start = document.get_y()
        document.grid(rows)
        drawn = document.get_y() - start
        measured = document.table_height(rows)
        self.assertGreaterEqual(measured, drawn)
        self.assertLess(measured, drawn * 1.25)

        # With room for the heading alone, heading and table start the next page together.
        document.set_y(document.h - document.b_margin - 30)
        page = document.page_no()
        pdf.render_blocks(document, blocks, None, None)
        self.assertEqual(document.page_no(), page + 1)
        self.assertGreater(document.get_y(), document.t_margin + drawn + 4)

    def test_brand_assets_are_in_place(self):
        import pdf
        self.assertTrue(pdf.LOGO.is_file())
        self.assertTrue(pdf.BACKGROUND.is_file())
        self.assertEqual(pdf.NAVY, (0, 12, 70))
        self.assertEqual(pdf.MANTRA, "Crescer com lucro. Construir com intenção.")


@unittest.skipUnless(LIBRARIES, NEEDS_LIBRARIES)
class MenteeFlow(unittest.TestCase):
    """Install into a new folder and run the commands the coach runs, as separate processes."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name) / "business plan 2027 da Ação"
        installer.install(self.project)
        self.command = self.project / ".agents/skills/escalar-business-plan/scripts/bp.py"

    def run_bp(self, *arguments: str, ok: bool = True) -> str:
        done = subprocess.run([sys.executable, str(self.command), *arguments], cwd=self.project,
                              capture_output=True, text=True, encoding="utf-8")
        if ok:
            self.assertEqual(done.returncode, 0, done.stderr or done.stdout)
        else:
            self.assertNotEqual(done.returncode, 0, done.stdout)
        return done.stdout + done.stderr

    def test_from_install_to_the_four_deliverables(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                data_file = self.project / "dados/modelo-financeiro.json"
                if data_file.exists():
                    data_file.unlink()
                word = "serviços" if kind == "servicos" else "indústria"
                self.assertIn(word, self.run_bp("init", "--type", kind, "--company", "Ação & Filhos, Lda."))
                created = json.loads(data_file.read_text(encoding="utf-8"))
                self.assertEqual((created["tipo"], created["empresa"]), (kind, "Ação & Filhos, Lda."))
                self.assertIn("já existe", self.run_bp("init", "--type", kind, ok=False))

                data = support.variant(kind)
                data["empresa"] = "Ação & Filhos, Lda."
                data_file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

                summary = self.run_bp("check")
                self.assertIn("Resumo do plano financeiro de 2027 · Ação & Filhos, Lda.", summary)
                self.assertIn("Alertas que pedem uma decisão:", summary)
                self.assertIn("Margem bruta: Contabilista, até 20 de janeiro", summary)
                everything = json.loads(self.run_bp("check", "--json"))
                self.assertAlmostEqual(everything["orcamento"]["receita_total"],
                                       model.compute(data)["orcamento"]["receita_total"])

                self.assertIn("Criado: entregaveis/fontes/business-plan-completo.md", self.run_bp("sources"))
                page = self.project / "entregaveis/fontes/business-plan-uma-pagina.md"
                page.write_text(page.read_text(encoding="utf-8").replace(
                    "[Segmento prioritário e porquê. O que deixamos de perseguir.]",
                    "Empresas de serviços do norte (F). Deixamos os pedidos pontuais."), encoding="utf-8")
                self.assertIn("Mantido: entregaveis/fontes/business-plan-uma-pagina.md", self.run_bp("sources"))
                self.assertIn("Deixamos os pedidos pontuais", page.read_text(encoding="utf-8"))

                made = self.run_bp("all")
                for name in DELIVERABLES:
                    self.assertIn(name, made)
                    self.assertGreater((self.project / "entregaveis" / name).stat().st_size, 5000, name)
                self.assertEqual(support.pdf_pages(self.project / "entregaveis" / DELIVERABLES[2]), 1)

                import workbook
                back = workbook.read(self.project / "entregaveis" / DELIVERABLES[0])
                self.assertEqual(json.dumps(model.compute(back), sort_keys=True),
                                 json.dumps(model.compute(data), sort_keys=True))

                # The mentee changes a value in Excel and the coach reads it back.
                from openpyxl import load_workbook
                book_path = self.project / "entregaveis" / DELIVERABLES[0]
                book = load_workbook(book_path)
                cell = workbook.ASSUMPTION_CELLS["common"]["reserva_minima"][0]
                book["Pressupostos"][cell] = 40000
                book.save(book_path)
                self.assertIn("Valores do Excel lidos", self.run_bp("import-excel"))
                self.assertEqual(json.loads(data_file.read_text(encoding="utf-8"))["pressupostos"]["reserva_minima"],
                                 40000)
                self.assertEqual(len(list((self.project / "dados/historico").glob("modelo-financeiro-*.json"))), 1)
                for stale in (self.project / "dados/historico").glob("*.json"):
                    stale.unlink()
                for stale in (self.project / "entregaveis/fontes").glob("*.md"):
                    stale.unlink()

    def test_commands_work_from_another_folder_with_the_project_option(self):
        done = subprocess.run([sys.executable, str(self.command), "--project", str(self.project),
                               "init", "--type", "industria"], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue((self.project / "dados/modelo-financeiro.json").is_file())
        self.assertFalse((ROOT / "dados").exists())

    def test_invalid_values_stop_the_generation_with_a_clear_message(self):
        self.run_bp("init", "--type", "servicos")
        data_file = self.project / "dados/modelo-financeiro.json"
        data = json.loads(data_file.read_text(encoding="utf-8"))
        data["pressupostos"]["prazo_recebimento"] = 7
        data_file.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("prazo_recebimento", self.run_bp("excel", ok=False))
        self.assertFalse((self.project / "entregaveis" / DELIVERABLES[0]).exists())

    def test_missing_data_file_explains_the_next_step(self):
        self.assertIn("bp.py init", self.run_bp("check", ok=False))


if __name__ == "__main__":
    unittest.main()
