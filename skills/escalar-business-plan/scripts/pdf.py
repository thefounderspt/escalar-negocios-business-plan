"""Branded PDF deliverables of the Escalar Negocios Business Plan 2027.

Turns the Markdown sources written during the coaching into PDF, with the
Escalar Negocios identity taken from the session deck (navy, gold, logo, Inter).
Needs fpdf2.
"""

from __future__ import annotations

import re
from datetime import date
from functools import lru_cache
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos
from fpdf.fonts import FontFace

import model

ASSETS = Path(__file__).resolve().parents[1] / "assets"
LOGO = ASSETS / "escalar-logo.png"
BACKGROUND = ASSETS / "escalar-background.jpg"
LOGO_RATIO = 369 / 686
# The typeface of the session deck, shipped with the package under the SIL Open Font License.
FONT = "Inter"
FONT_FILES = {"": ASSETS / "fonts" / "Inter-Regular.ttf", "B": ASSETS / "fonts" / "Inter-Bold.ttf"}

NAVY = (0, 12, 70)
DEEP = (2, 3, 31)
GOLD = (221, 168, 113)
GOLD_DARK = (176, 124, 62)
INK = (24, 30, 66)
MUTED = (88, 96, 136)
LAVENDER = (201, 204, 221)
PAPER = (250, 249, 245)
BEIGE = (243, 231, 216)
WHITE = (255, 255, 255)
RED = (192, 0, 0)

BRAND = "Escalar Negócios"
MANTRA = "Crescer com lucro. Construir com intenção."
MONTH_NAMES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
               "outubro", "novembro", "dezembro"]

# Typographic characters the documents do not use, mapped to plain ones.
_REPLACEMENTS = {
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u00ab": '"', "\u00bb": '"', "\u2018": "'", "\u2019": "'",
    "\u2014": "-", "\u2013": "-", "\u2212": "-", "\u2192": "->", "\u2264": "<=", "\u2265": ">=", "\u2026": "...",
    "\u2022": "\u00b7", "\t": " ",
}


SHORT_TABLE = 6  # rows, heading included: a table this short is not split across pages

# A number never breaks across lines: "40 000 €" and "25 %" stay together.
_NUMBER_SPACE = re.compile(r"(?<=\d) (?=\d{3}(?!\d)|€|%)")


@lru_cache(maxsize=1)
def _drawable() -> frozenset[int]:
    """The characters the brand typeface has."""
    from fontTools.ttLib import TTFont
    font = TTFont(str(FONT_FILES[""]), lazy=True)
    try:
        return frozenset(font.getBestCmap())
    finally:
        font.close()


def clean(text) -> str:
    """Text ready to draw: plain quotes and dashes, and only characters the brand typeface has."""
    text = "" if text is None else str(text)
    for old, new in _REPLACEMENTS.items():
        text = text.replace(old, new)
    text = _NUMBER_SPACE.sub("\u00a0", text)
    drawable = _drawable()
    return "".join(char if ord(char) in drawable or char.isspace() else "?" for char in text)


def today_text() -> str:
    now = date.today()
    return f"{now.day} de {MONTH_NAMES[now.month - 1]} de {now.year}"


class BrandPDF(FPDF):
    # Only **bold** is read as Markdown. The other markers are moved to control
    # characters, so blanks such as ________ are printed as written.
    MARKDOWN_ITALICS_MARKER = "\x01\x01"
    MARKDOWN_UNDERLINE_MARKER = "\x02\x02"
    MARKDOWN_STRIKETHROUGH_MARKER = "\x03\x03"

    def __init__(self, title: str, company: str = "", orientation: str = "portrait", scale: float = 1.0,
                 banner: bool = False):
        super().__init__(orientation=orientation, unit="mm", format="A4")
        for style, path in FONT_FILES.items():
            self.add_font(FONT, style, str(path))
        self.doc_title = clean(title)
        self.company = clean(company)
        self.scale = scale
        self.banner = banner
        self.has_cover = False
        self.set_title(self.doc_title)
        self.set_author(BRAND)
        self.set_margins(15, 24, 15)
        self.set_auto_page_break(True, margin=17)
        self.alias_nb_pages()

    # Sizes follow the scale, so a one page document can shrink to fit.
    def size(self, points: float) -> float:
        return points * self.scale

    def line_height(self, points: float) -> float:
        return points * self.scale * 0.48

    def header(self):
        if self.has_cover and self.page_no() == 1:
            return
        if self.banner and self.page_no() == 1:
            height = 24
            self.set_fill_color(*NAVY)
            self.rect(0, 0, self.w, height, style="F")
            self.set_fill_color(*GOLD)
            self.rect(0, height, self.w, 0.7, style="F")
            logo_height = 16
            self.image(str(LOGO), x=self.l_margin, y=(height - logo_height) / 2, h=logo_height)
            text_x = self.l_margin + logo_height / LOGO_RATIO + 8
            self.set_xy(text_x, 5.5)
            self.set_font(FONT, "B", 15)
            self.set_text_color(*WHITE)
            self.cell(0, 7, self.doc_title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.set_x(text_x)
            self.set_font(FONT, "", 9.5)
            self.set_text_color(*GOLD)
            subtitle = " · ".join(part for part in (self.company, today_text()) if part)
            self.cell(0, 6, subtitle)
            self.set_y(height + 5)
            return
        height = 13
        self.set_fill_color(*NAVY)
        self.rect(0, 0, self.w, height, style="F")
        self.set_fill_color(*GOLD)
        self.rect(0, height, self.w, 0.5, style="F")
        logo_height = 9.5
        self.image(str(LOGO), x=self.l_margin, y=(height - logo_height) / 2, h=logo_height)
        self.set_xy(self.l_margin, 3.2)
        self.set_font(FONT, "", 8)
        self.set_text_color(*LAVENDER)
        label = " · ".join(part for part in (self.doc_title, self.company) if part)
        self.cell(0, 6.5, label, align="R")
        self.set_y(height + 7)

    def footer(self):
        if self.has_cover and self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_draw_color(*GOLD)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.set_y(-10.5)
        self.set_font(FONT, "", 7.5)
        self.set_text_color(*MUTED)
        self.cell(0, 5, clean(f"{BRAND} · {MANTRA}"), align="L")
        self.set_x(self.l_margin)
        self.cell(0, 5, f"Página {self.page_no()} de {{nb}}", align="R")

    # Building blocks

    def cover(self, kicker: str, subtitle: str = ""):
        self.has_cover = True
        self.add_page()
        self.set_auto_page_break(False)
        self.image(str(BACKGROUND), x=0, y=0, w=self.w, h=self.h)
        logo_width = 78
        self.image(str(LOGO), x=(self.w - logo_width) / 2, y=46, w=logo_width)
        self.set_y(118)
        self.set_font(FONT, "B", 10)
        self.set_text_color(*GOLD)
        self.cell(0, 6, clean(kicker.upper()), align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(4)
        self.set_font(FONT, "B", 27)
        self.set_text_color(*WHITE)
        self.multi_cell(0, 12, self.doc_title, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        if subtitle:
            self.ln(3)
            self.set_font(FONT, "", 12)
            self.set_text_color(*LAVENDER)
            self.multi_cell(0, 6.5, clean(subtitle), align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(12)
        self.set_fill_color(*GOLD)
        self.rect((self.w - 26) / 2, self.get_y(), 26, 0.8, style="F")
        self.ln(9)
        if self.company:
            self.set_font(FONT, "B", 17)
            self.set_text_color(*GOLD)
            self.multi_cell(0, 8, self.company, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2)
        self.set_font(FONT, "", 10.5)
        self.set_text_color(*LAVENDER)
        self.cell(0, 6, clean(today_text()), align="C")
        self.set_y(self.h - 30)
        self.set_font(FONT, "B", 12)
        self.set_text_color(*GOLD)
        self.cell(0, 6, clean(MANTRA), align="C")
        self.set_auto_page_break(True, margin=17)

    def heading(self, text: str, level: int):
        text = clean(text)
        if level == 1:
            if self.get_y() > self.h - 45:
                self.new_page()
            self.ln(self.size(2))
            self.set_font(FONT, "B", self.size(17))
            self.set_text_color(*NAVY)
            self.multi_cell(0, self.line_height(19), text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.set_fill_color(*GOLD)
            self.rect(self.l_margin, self.get_y() + self.size(0.8), 18, 0.9, style="F")
            self.ln(self.size(4.5))
        elif level == 2:
            if self.get_y() > self.h - 38:
                self.new_page()
            self.ln(self.size(2.5))
            self.set_font(FONT, "B", self.size(12.5))
            self.set_text_color(*NAVY)
            self.multi_cell(0, self.line_height(14), text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.ln(self.size(1.2))
        else:
            if self.get_y() > self.h - 32:
                self.new_page()
            self.ln(self.size(1.5))
            self.set_font(FONT, "B", self.size(9))
            self.set_text_color(*GOLD_DARK)
            self.multi_cell(0, self.line_height(10.5), text.upper(), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.ln(self.size(0.8))

    def new_page(self):
        """A page break made by the layout keeps the orientation of the current page."""
        self.add_page(orientation=self.cur_orientation)

    def ensure_space(self, millimetres: float):
        """Start a new page when less than this much room is left."""
        if self.get_y() + millimetres > self.h - self.b_margin:
            self.new_page()

    def paragraph(self, text: str, size: float = 10, color=INK, gap: float = 2.0):
        self.set_font(FONT, "", self.size(size))
        self.set_text_color(*color)
        self.multi_cell(0, self.line_height(size + 1.4), clean(text), markdown=True, align="L",
                        new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(self.size(gap))

    def bullet(self, text: str, marker: str = "·"):
        size = 10
        indent = self.size(5.5)
        height = self.line_height(size + 1.4)
        if self.get_y() + height > self.h - self.b_margin:
            self.new_page()
        if marker == "·":
            side = self.size(1.3)
            self.set_fill_color(*GOLD)
            self.rect(self.l_margin + self.size(1.6), self.get_y() + (height - side) / 2, side, side, style="F")
            self.set_x(self.l_margin + indent)
        else:
            self.set_font(FONT, "B", self.size(size))
            self.set_text_color(*GOLD_DARK)
            self.cell(indent, height, clean(marker), align="L")
        self.set_font(FONT, "", self.size(size))
        self.set_text_color(*INK)
        left = self.l_margin
        self.set_left_margin(left + indent)
        self.multi_cell(0, self.line_height(size + 1.4), clean(text), markdown=True, align="L",
                        new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_left_margin(left)
        self.set_x(left)
        self.ln(self.size(0.7))

    def callout(self, text: str):
        """Central question or decision: beige box with a gold bar."""
        size = 10.5
        width = self.w - self.l_margin - self.r_margin
        self.set_font(FONT, "" if "**" in text else "B", self.size(size))
        lines = self.multi_cell(width - 9, self.line_height(size + 1.6), clean(text), markdown=True, align="L",
                                dry_run=True, output="LINES")
        height = len(lines) * self.line_height(size + 1.6) + self.size(5)
        if self.get_y() + height > self.h - self.b_margin:
            self.new_page()
        top = self.get_y()
        self.set_fill_color(*BEIGE)
        self.rect(self.l_margin, top, width, height, style="F")
        self.set_fill_color(*GOLD)
        self.rect(self.l_margin, top, 1.4, height, style="F")
        self.set_xy(self.l_margin + 5, top + self.size(2.5))
        self.set_text_color(*NAVY)
        left = self.l_margin
        self.set_left_margin(left + 5)
        self.multi_cell(width - 9, self.line_height(size + 1.6), clean(text), markdown=True, align="L",
                        new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_left_margin(left)
        self.set_xy(left, top + height)
        self.ln(self.size(3))

    def grid(self, rows: list[list[str]], widths: list[float] | None = None, align: list[str] | None = None,
             size: float = 8.5, bold_rows: set[int] | None = None, section_rows: set[int] | None = None,
             first_column_bold: bool = False, red_cells: set[tuple[int, int]] | None = None,
             padding: float = 1.1, title: str | None = None):
        """A table. The first row is the heading and repeats on every page.

        A title is drawn above the table and never stays alone at the foot of a page.
        """
        if not rows:
            return
        columns = max(len(row) for row in rows)
        rows = [[clean(cell) for cell in row] + [""] * (columns - len(row)) for row in rows]
        total = self.w - self.l_margin - self.r_margin
        if widths is None:
            widths = self._auto_widths(rows, columns)
        widths = [w * total / sum(widths) for w in widths]
        # A short table stays in one piece when it fits on a page.
        short = len(rows) <= SHORT_TABLE
        room = self._grid_height(rows, widths, size, padding) if short else self.size(30)
        if title:
            self.ensure_space(min(self.size(16) + room, self.usable_height() * 0.7))
            self.heading(title, 2)
        elif short:
            self.ensure_space(min(room, self.usable_height() * 0.7))
        align = align or ["LEFT"] * columns
        bold_rows = bold_rows or set()
        section_rows = section_rows or set()
        red_cells = red_cells or set()
        self.set_font(FONT, "", self.size(size))
        self.set_text_color(*INK)
        self.set_draw_color(*LAVENDER)
        self.set_line_width(0.15)
        heading_style = FontFace(emphasis="BOLD", color=WHITE, fill_color=NAVY)
        with self.table(col_widths=tuple(widths), text_align=tuple(align), headings_style=heading_style,
                        line_height=self.line_height(size + 1.6), padding=self.size(padding), markdown=True,
                        borders_layout="ALL", repeat_headings=1) as table:
            for index, row in enumerate(rows):
                line = table.row()
                if index in section_rows:
                    line.cell(row[0], colspan=columns, style=FontFace(emphasis="BOLD", color=NAVY, fill_color=BEIGE))
                    continue
                fill = PAPER if index % 2 == 0 else WHITE
                for column, cell in enumerate(row):
                    if index == 0:
                        line.cell(cell)
                        continue
                    emphasis = "BOLD" if index in bold_rows or (first_column_bold and column == 0) else ""
                    color = RED if (index, column) in red_cells else INK
                    line.cell(cell, style=FontFace(emphasis=emphasis, color=color, fill_color=fill))
        self.ln(self.size(3.5))

    def usable_height(self) -> float:
        return self.h - self.t_margin - self.b_margin

    def table_height(self, rows: list[list[str]], size: float = 8.5, padding: float = 1.1) -> float:
        """How tall a table will be, measured before drawing it."""
        columns = max(len(row) for row in rows)
        rows = [[clean(cell) for cell in row] + [""] * (columns - len(row)) for row in rows]
        total = self.w - self.l_margin - self.r_margin
        widths = self._auto_widths(rows, columns)
        return self._grid_height(rows, [w * total / sum(widths) for w in widths], size, padding)

    def _grid_height(self, rows: list[list[str]], widths: list[float], size: float, padding: float) -> float:
        self.set_font(FONT, "B", self.size(size))
        inner = self.size(padding) * 2
        height = self.size(3.5)
        for row in rows:
            lines = max(self._lines(cell, width - inner) for cell, width in zip(row, widths))
            height += lines * self.line_height(size + 1.6) + inner
        return height * 1.08

    def _lines(self, text: str, width: float) -> int:
        lines, used = 1, 0.0
        space = self.get_string_width(" ")
        for word in text.replace("**", "").split():
            length = self.get_string_width(word)
            if used and used + space + length > width:
                lines, used = lines + 1, length
            else:
                used += (space if used else 0) + length
        return lines

    @staticmethod
    def _auto_widths(rows: list[list[str]], columns: int) -> list[float]:
        widths = []
        for column in range(columns):
            cells = [row[column] for row in rows]
            longest_word = max((len(word) for cell in cells for word in cell.split()), default=1)
            longest_cell = max((len(cell) for cell in cells), default=1)
            widths.append(max(longest_word * 1.2, longest_cell ** 0.62 * 2.6, 7))
        return widths


# Markdown source

_TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
_NUMBERED = re.compile(r"^(\d+)[.)]\s+(.*)$")
_DIRECTIVE = re.compile(r"^\[\[([a-z-]+)\]\]$")


def parse_markdown(text: str) -> list[tuple]:
    """A small Markdown subset: headings, paragraphs, lists, quotes, tables and directives."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    blocks: list[tuple] = []
    paragraph: list[str] = []
    lines = text.splitlines()
    i = 0

    def flush():
        if paragraph:
            blocks.append(("paragraph", " ".join(paragraph)))
            paragraph.clear()

    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            flush()
        elif _DIRECTIVE.match(stripped):
            flush()
            blocks.append(("directive", _DIRECTIVE.match(stripped).group(1)))
        elif stripped.startswith("#"):
            flush()
            level = len(stripped) - len(stripped.lstrip("#"))
            blocks.append(("heading", min(level, 3), stripped.lstrip("#").strip()))
        elif stripped.startswith(">"):
            flush()
            quote = [stripped.lstrip(">").strip()]
            while i + 1 < len(lines) and lines[i + 1].strip().startswith(">"):
                i += 1
                quote.append(lines[i].strip().lstrip(">").strip())
            blocks.append(("callout", " ".join(part for part in quote if part)))
        elif stripped.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = lines[i].strip()
                if not _TABLE_RULE.match(row):
                    cells = [cell.strip() for cell in row.strip("|").split("|")]
                    rows.append([cell.replace("<br>", "\n") for cell in cells])
                i += 1
            i -= 1
            blocks.append(("table", rows))
        elif stripped.startswith(("- ", "* ")):
            flush()
            blocks.append(("bullet", stripped[2:].strip(), "·"))
        elif _NUMBERED.match(stripped):
            flush()
            match = _NUMBERED.match(stripped)
            blocks.append(("bullet", match.group(2), match.group(1) + "."))
        elif stripped in ("---", "***"):
            flush()
        else:
            paragraph.append(stripped)
        i += 1
    flush()
    return blocks


def document_title(blocks: list[tuple], fallback: str) -> str:
    for block in blocks:
        if block[0] == "heading" and block[1] == 1:
            return block[2]
    return fallback


def render_blocks(pdf: BrandPDF, blocks: list[tuple], results: dict | None, data: dict | None,
                  skip_first_title: bool = False, first_column_bold: bool = False):
    skipped = not skip_first_title
    for index, block in enumerate(blocks):
        kind = block[0]
        if kind == "heading":
            if block[1] == 1 and not skipped:
                skipped = True
                continue
            pdf.ensure_space(_room_for_headings(pdf, blocks, index))
            pdf.heading(block[2], block[1])
        elif kind == "paragraph":
            pdf.paragraph(block[1])
        elif kind == "bullet":
            pdf.bullet(block[1], block[2])
        elif kind == "callout":
            pdf.callout(block[1])
        elif kind == "table":
            pdf.grid(block[1], first_column_bold=first_column_bold)
        elif kind == "directive":
            name = block[1]
            if name == "pagina":
                pdf.add_page()
            elif results is None:
                pdf.paragraph("Modelo financeiro ainda por preencher.", color=MUTED)
            elif name == "financeiro":
                financial_annex(pdf, results, data)
            elif name == "indicadores":
                key_figures(pdf, results)
            elif name == "resumo-financeiro":
                summary_table(pdf, results)
            elif name == "pendencias-financeiras":
                pending_table(pdf, data)


def _room_for_headings(pdf: BrandPDF, blocks: list[tuple], index: int) -> float:
    """Room that a run of headings and central questions needs so that it stays with the table under it."""
    room = 0.0
    for block in blocks[index:]:
        if block[0] == "heading":
            room += pdf.size(22 if block[1] == 1 else 16)
        elif block[0] == "callout":
            room += pdf.size(18)
        elif block[0] == "table":
            short = len(block[1]) <= SHORT_TABLE
            room += pdf.table_height(block[1]) if short else pdf.size(30)
            return min(room, pdf.usable_height() * 0.7)
        elif block[0] == "directive" and block[1] != "pagina":
            return room + pdf.size(30)
        else:
            break
    return 0.0


# Financial tables, drawn from the model results

def key_figures(pdf: BrandPDF, results: dict):
    summary = results["resumo"]
    rows = [
        ["Receita 2027", "Margem bruta %", "Resultado líquido", "Tesouraria no fim do ano",
         "Tesouraria mínima no ano", "Dividendos pretendidos"],
        [model.euro(summary["receita_2027"]), model.pct(summary["margem_bruta_pct_2027"]),
         model.euro(summary["resultado_liquido_2027"]), model.euro(summary["tesouraria_fim_2027"]),
         model.euro(summary["tesouraria_minima"]), model.euro(summary["dividendos_pretendidos"])],
    ]
    pdf.grid(rows, widths=[1] * 6, align=["CENTER"] * 6, bold_rows={1})


def summary_table(pdf: BrandPDF, results: dict):
    s = results["resumo"]
    industry = results["tipo"] == "industria"
    rows = [["Indicador", "2026 (fecho)", "2027 (plano)", "Leitura"]]
    sections = set()

    def section(title):
        sections.add(len(rows))
        rows.append([title])

    section("Crescimento")
    rows.append(["Receita", model.euro(s["receita_2026"]), model.euro(s["receita_2027"]), s["leitura_receita"]])
    section("Lucro")
    rows.append(["Margem bruta %", model.pct(s["margem_bruta_pct_2026"]), model.pct(s["margem_bruta_pct_2027"]), s["leitura_margem"]])
    rows.append(["Remuneração dos sócios pelo trabalho", model.euro(s["remuneracao_socios_2026"]),
                 model.euro(s["remuneracao_socios_2027"]), s["leitura_socios"]])
    rows.append(["Resultado operacional", model.euro(s["resultado_operacional_2026"]),
                 model.euro(s["resultado_operacional_2027"]), s["leitura_resultado_operacional"]])
    rows.append(["Resultado líquido", model.euro(s["resultado_liquido_2026"]), model.euro(s["resultado_liquido_2027"]),
                 s["leitura_resultado_liquido"]])
    rows.append(["Margem líquida %", model.pct(s["margem_liquida_pct_2026"]), model.pct(s["margem_liquida_pct_2027"]), ""])
    section("Tesouraria")
    rows.append(["Tesouraria no fim do ano", model.euro(s["tesouraria_fim_2026"]), model.euro(s["tesouraria_fim_2027"]), ""])
    rows.append(["Tesouraria mínima no ano", "", model.euro(s["tesouraria_minima"]), s["leitura_tesouraria"]])
    rows.append(["Mês de maior pressão", "", s["mes_maior_pressao"], ""])
    rows.append(["Meses abaixo da reserva mínima", "", model.count(s["meses_abaixo_reserva"]), ""])
    section("Dividendos")
    rows.append(["Dividendos pretendidos", model.euro(s["dividendos_2026"]), model.euro(s["dividendos_pretendidos"]), ""])
    rows.append(["Limite indicativo de dividendos", "", model.euro(s["limite_dividendos"]), s["leitura_dividendos"]])
    rows.append(["Verificação", "", s["verificacao_dividendos"], ""])
    section("Limites e coerência")
    rows.append(["Maior custo mensal de estrutura", "", model.euro(s["maior_custo_estrutura"]), s["leitura_estrutura"]])
    rows.append(["Investimento total", "", model.euro(s["investimento_total"]), s["leitura_investimento"]])
    rows.append(["Ponte de receita e orçamento", "", s["ponte_e_orcamento"], ""])
    section("Cenário adverso")
    rows.append(["Resultado operacional (adverso)", "", model.euro(s["adverso_resultado_operacional"]), ""])
    rows.append(["Tesouraria mínima (adverso)", "", model.euro(s["adverso_tesouraria_minima"]), s["leitura_adverso"]])
    section("Capacidade")
    rows.append(["Utilização máxima da capacidade" if industry else "Ocupação máxima da equipa", "",
                 model.pct(s["utilizacao_maxima"]), s["leitura_capacidade"]])
    rows.append(["Mês de maior utilização" if industry else "Mês de maior ocupação", "", s["mes_maior_utilizacao"], ""])
    if industry:
        rows.append(["Stock no fim do ano", model.euro(s["stock_2026"]), model.euro(s["stock_2027"]), s["leitura_stock"]])
    warning_words = ("Rever", "Prejuízo", "Fatura mais", "Abaixo", "Ultrapassa", "Num ano pior", "acima do limite",
                     "Mais dinheiro")
    red = {(i, c) for i, row in enumerate(rows) for c, cell in enumerate(row)
           if c >= 2 and any(word in cell for word in warning_words)}
    pdf.grid(rows, widths=[3.1, 1.3, 1.3, 3.6], align=["LEFT", "RIGHT", "RIGHT", "LEFT"], section_rows=sections,
             red_cells=red)
    pdf.paragraph("O limite indicativo de dividendos é uma referência de gestão. A distribuição legal depende dos "
                  "resultados distribuíveis e das reservas; confirma com o teu contabilista.", size=8, color=MUTED)


def pending_table(pdf: BrandPDF, data: dict | None, title: str | None = None):
    items = model.pending_items(data) if data else []
    if not items:
        if title:
            pdf.heading(title, 2)
        pdf.paragraph("Sem valores de 2026 marcados como \"Não sei\".", color=MUTED)
        return
    rows = [["Dado em falta", "Pendência: responsável e prazo"]]
    rows += [[item["dado"], item["pendencia"] or "Por definir"] for item in items]
    pdf.grid(rows, widths=[1, 1], title=title)


def _monthly_grid(pdf: BrandPDF, title: str, lines: list[tuple], total_label: str = "Total 2027"):
    """lines: (label, 12 values, total or None, format, bold)."""
    header = [title] + model.MONTHS + [total_label]
    rows = [header]
    bold = set()
    red = set()
    for label, values, total, fmt, is_bold in lines:
        if values is None:
            rows.append([label])
            continue
        if is_bold:
            bold.add(len(rows))
        cells = []
        for column, value in enumerate(list(values) + [total]):
            if isinstance(value, str) or value is None:
                cells.append(value or "")
                if value == "Abaixo":
                    red.add((len(rows), column + 1))
            else:
                cells.append(fmt(value))
                if value < 0:
                    red.add((len(rows), column + 1))
        rows.append([label] + cells)
    sections = {i for i, row in enumerate(rows) if len(row) == 1}
    pdf.grid(rows, widths=[4.6] + [1.18] * 12 + [1.45], align=["LEFT"] + ["RIGHT"] * 13, size=6.2,
             bold_rows=bold, section_rows=sections, red_cells=red, padding=0.55)


def financial_annex(pdf: BrandPDF, results: dict, data: dict | None):
    """The financial model inside the complete plan: summary, bridge, structure, budget, treasury, adverse."""
    industry = results["tipo"] == "industria"
    budget, treasury, adverse, bridge = results["orcamento"], results["tesouraria"], results["adverso"], results["ponte"]
    raw_bridge = (data or {}).get("ponte") or {}

    pdf.heading("Resumo do plano financeiro de 2027", 2)
    summary_table(pdf, results)

    rows = [["Componente", "Valor", "Contratado ou estimado", "Como sabemos"],
            ["Receita de 2026 (previsão de fecho)", model.euro(bridge["receita_2026"]), "", ""]]
    for key, label in model.BRIDGE_ROWS:
        line = raw_bridge.get(key) or {}
        rows.append([label, model.euro(bridge["valores"][key]), line.get("tipo") or "", line.get("como_sabemos") or ""])
    bold = {len(rows)}
    rows.append(["Receita prevista de 2027", model.euro(bridge["receita_prevista"]), "", ""])
    rows.append(["Crescimento face a 2026", model.pct(bridge["crescimento"]), "", ""])
    rows.append(["Peso da receita contratada na previsão", model.pct(bridge["peso_contratado"]), "", ""])
    pdf.grid(rows, widths=[3.2, 1.3, 1.7, 3.6], align=["LEFT", "RIGHT", "LEFT", "LEFT"], bold_rows=bold,
             title="Ponte de receita · de 2026 para 2027")
    rows = [["Funil comercial para novos clientes", "Valor"],
            ["Novos clientes necessários em 2027", model.count(model.num(raw_bridge.get("novos_clientes")))],
            ["Receita média anual por novo cliente (ano completo)", model.euro(model.num(raw_bridge.get("receita_media_novo_cliente")))],
            ["Fator de entrada ao longo do ano", model.pct(model.num(raw_bridge.get("fator_entrada")))],
            ["Receita de novos clientes em 2027", model.euro(bridge["receita_novos_clientes"])],
            ["Taxa de fecho sobre oportunidades qualificadas", model.pct(model.num(raw_bridge.get("taxa_fecho")))],
            ["Oportunidades qualificadas necessárias no ano", model.count(bridge["oportunidades_ano"])],
            ["Oportunidades qualificadas por mês", model.count(bridge["oportunidades_mes"], 1)],
            ["Verificação com o orçamento", bridge["estado"]]]
    pdf.grid(rows, widths=[3.4, 1.6], align=["LEFT", "RIGHT"])

    capacity_title = "Capacidade acrescentada (unid./mês)" if industry else "Horas faturáveis acrescentadas (mês)"
    rows = [["Função ou recurso", "Tipo", "Hoje", "Necessário em 2027", "Gatilho", "Mês de entrada",
             "Custo mensal por unidade", "Custo em 2027", capacity_title]]
    for line in results["estrutura"]:
        entry = line.get("mes")
        rows.append([line.get("funcao") or "", line.get("tipo") or "", model.count(model.num(line.get("hoje"))),
                     model.count(model.num(line.get("necessario"))), line.get("gatilho") or "",
                     model.MONTHS[int(entry) - 1] if model.is_number(entry) and 1 <= entry <= 12 else "",
                     model.euro(model.num(line.get("custo_mensal"))), model.euro(line["custo_2027"]),
                     model.count(model.num(line.get("capacidade")))])
    if len(rows) == 1:
        rows.append(["Sem reforços planeados"] + [""] * 8)
    bold = {len(rows)}
    rows.append(["Total dos reforços", "", "", "", "", "", "", model.euro(results["estrutura_total_2027"]), ""])
    pdf.grid(rows, widths=[2.3, 1.35, 0.8, 1.55, 2.5, 1.05, 1.35, 1.25, 1.85],
             align=["LEFT", "LEFT", "RIGHT", "RIGHT", "LEFT", "CENTER", "RIGHT", "RIGHT", "RIGHT"], size=7,
             bold_rows=bold, title="Plano de estrutura de 2027")
    pdf.paragraph("Cada reforço entra quando o gatilho acontece, não quando a vontade aparece.", size=8.5, color=MUTED)

    # The monthly tables need the width of a landscape page.
    pdf.add_page(orientation="landscape")
    pdf.heading("Orçamento mensal de 2027", 2)
    lines: list[tuple] = []
    if industry:
        lines.append(("Unidades vendidas por produto", None, None, None, False))
        for line in budget["receita_linhas"]:
            lines.append((line["nome"], line["unidades"], line["unidades_total"], model.count, False))
        lines.append(("Total de unidades vendidas", budget["unidades"], budget["unidades_total"], model.count, True))
        lines.append(("Receita por produto", None, None, None, False))
    else:
        lines.append(("Receita por oferta", None, None, None, False))
    for line in budget["receita_linhas"]:
        lines.append((line["nome"], line["meses"], line["total"], model.euro, False))
    lines.append(("Receita total", budget["receita"], budget["receita_total"], model.euro, True))
    lines.append(("Total de custos diretos", budget["custos_diretos"], budget["custos_diretos_total"], model.euro, False))
    lines.append(("Margem bruta", budget["margem_bruta"], budget["margem_bruta_total"], model.euro, True))
    lines.append(("Margem bruta %", budget["margem_bruta_pct"], budget["margem_bruta_pct_total"], model.pct, False))
    lines.append(("Capacidade de produção" if industry else "Capacidade da equipa", None, None, None, False))
    if industry:
        lines.append(("Unidades a produzir", budget["capacidade_necessaria"], sum(budget["capacidade_necessaria"]), model.count, False))
        lines.append(("Capacidade disponível (unidades por mês)", budget["capacidade_disponivel"], sum(budget["capacidade_disponivel"]), model.count, False))
        lines.append(("Utilização da capacidade (total: máximo do ano)", budget["utilizacao"], budget["utilizacao_maxima"], model.pct, True))
    else:
        lines.append(("Horas vendidas necessárias", budget["capacidade_necessaria"], sum(budget["capacidade_necessaria"]), model.count, False))
        lines.append(("Horas faturáveis disponíveis", budget["capacidade_disponivel"], sum(budget["capacidade_disponivel"]), model.count, False))
        lines.append(("Taxa de ocupação da equipa (total: máximo do ano)", budget["utilizacao"], budget["utilizacao_maxima"], model.pct, True))
    lines.append(("Custos de estrutura", None, None, None, False))
    for line in budget["estrutura_linhas"]:
        lines.append((line["nome"], line["meses"], line["total"], model.euro, False))
    lines.append(("Reforços do plano de estrutura", budget["reforcos"], sum(budget["reforcos"]), model.euro, False))
    lines.append(("Remuneração dos sócios pelo trabalho", budget["remuneracao_socios"], sum(budget["remuneracao_socios"]), model.euro, False))
    lines.append(("Total de custos de estrutura", budget["estrutura"], budget["estrutura_total"], model.euro, True))
    lines.append(("Resultado", None, None, None, False))
    lines.append(("EBITDA (margem bruta menos estrutura)", budget["ebitda"], budget["ebitda_total"], model.euro, True))
    lines.append(("Amortizações", budget["amortizacoes"], sum(budget["amortizacoes"]), model.euro, False))
    lines.append(("Resultado operacional", budget["resultado_operacional"], budget["resultado_operacional_total"], model.euro, True))
    lines.append(("Juros", budget["juros"], sum(budget["juros"]), model.euro, False))
    lines.append(("Resultado antes de impostos", budget["resultado_antes_impostos"], budget["resultado_antes_impostos_total"], model.euro, False))
    lines.append(("IRC estimado (distribuído pelos 12 meses)", budget["irc"], budget["irc_total"], model.euro, False))
    lines.append(("Resultado líquido", budget["resultado_liquido"], budget["resultado_liquido_total"], model.euro, True))
    lines.append(("Margem líquida %", budget["margem_liquida_pct"], budget["margem_liquida_pct_total"], model.pct, False))
    _monthly_grid(pdf, "Valores sem IVA", lines)

    pdf.add_page(orientation="landscape")
    pdf.heading("Tesouraria mensal de 2027", 2)
    lines = [
        ("Saldo inicial", treasury["saldo_inicial"], None, model.euro, True),
        ("Entradas", None, None, None, False),
        ("Recebimentos de clientes", treasury["recebimentos"], sum(treasury["recebimentos"]), model.euro, False),
        ("Novo financiamento bancário", treasury["financiamento"], sum(treasury["financiamento"]), model.euro, False),
        ("Entradas de dinheiro dos sócios", treasury["entradas_socios"], sum(treasury["entradas_socios"]), model.euro, False),
        ("Total de entradas", treasury["entradas"], sum(treasury["entradas"]), model.euro, True),
        ("Saídas", None, None, None, False),
        ("Pagamentos a fornecedores (custos diretos)", treasury["pagamentos_fornecedores"], sum(treasury["pagamentos_fornecedores"]), model.euro, False),
        ("Custos de estrutura (inclui remuneração dos sócios)", treasury["estrutura"], sum(treasury["estrutura"]), model.euro, False),
        ("Juros", treasury["juros"], sum(treasury["juros"]), model.euro, False),
        ("Amortização de capital da dívida", treasury["amortizacao_divida"], sum(treasury["amortizacao_divida"]), model.euro, False),
        ("Impostos pagos (IRC de 2026, pagamentos por conta)", treasury["impostos"], sum(treasury["impostos"]), model.euro, False),
        ("Investimentos", treasury["investimentos"], sum(treasury["investimentos"]), model.euro, False),
    ]
    if industry:
        lines.append(("Aumento de stock (dinheiro preso em existências)", treasury["aumento_stock"], sum(treasury["aumento_stock"]), model.euro, False))
    lines += [
        ("Dividendos pagos aos sócios", treasury["dividendos"], sum(treasury["dividendos"]), model.euro, False),
        ("Total de saídas", treasury["saidas"], sum(treasury["saidas"]), model.euro, True),
        ("Saldo", None, None, None, False),
        ("Fluxo do mês", treasury["fluxo"], sum(treasury["fluxo"]), model.euro, True),
        ("Saldo final de tesouraria", treasury["saldo_final"], treasury["saldo_final"][-1], model.euro, True),
        ("Reserva mínima de tesouraria", [treasury["reserva_minima"]] * 12, None, model.euro, False),
        ("Folga face à reserva mínima", treasury["folga"], None, model.euro, False),
        ("Alerta", treasury["alerta"], None, str, False),
    ]
    if industry:
        lines.append(("Existências no fim do mês", treasury["existencias"], None, model.euro, False))
    _monthly_grid(pdf, "Valores sem IVA", lines)

    pdf.ensure_space(62)
    pdf.heading("Cenário adverso", 2)
    pdf.paragraph("O mesmo plano, com menos vendas, menos margem e recebimentos mais lentos.", size=8.5, color=MUTED)
    lines = [
        ("Receita (adversa)", adverse["receita"], adverse["receita_total"], model.euro, False),
        ("Margem bruta (adversa)", adverse["margem_bruta"], adverse["margem_bruta_total"], model.euro, False),
        ("Resultado operacional (adverso)", adverse["resultado_operacional"], adverse["resultado_operacional_total"], model.euro, True),
        ("Saldo final de tesouraria (adverso)", adverse["saldo_final"], adverse["saldo_final"][-1], model.euro, True),
        ("Alerta face à reserva mínima", adverse["alerta"], None, str, False),
    ]
    _monthly_grid(pdf, "Valores sem IVA", lines)

    pdf.add_page(orientation="portrait")
    pdf.heading("Plano base contra cenário adverso", 2)
    rows = [["Indicador", "Plano base", "Adverso", "Diferença"]]
    pairs = [
        ("Receita anual", budget["receita_total"], adverse["receita_total"]),
        ("Margem bruta", budget["margem_bruta_total"], adverse["margem_bruta_total"]),
        ("EBITDA", budget["ebitda_total"], adverse["ebitda_total"]),
        ("Resultado operacional", budget["resultado_operacional_total"], adverse["resultado_operacional_total"]),
        ("Tesouraria mínima no ano", treasury["saldo_minimo"], adverse["saldo_minimo"]),
    ]
    for label, base, worse in pairs:
        rows.append([label, model.euro(base), model.euro(worse), model.euro(worse - base)])
    rows.append(["Meses abaixo da reserva mínima", model.count(treasury["meses_abaixo"]), model.count(adverse["meses_abaixo"]),
                 model.count(adverse["meses_abaixo"] - treasury["meses_abaixo"])])
    rows.append(["Mês de maior pressão de tesouraria", treasury["mes_maior_pressao"], adverse["mes_maior_pressao"], ""])
    red = {(i, c) for i, row in enumerate(rows) for c, cell in enumerate(row) if c >= 1 and cell.startswith("(")}
    pdf.grid(rows, widths=[3, 1.4, 1.4, 1.4], align=["LEFT", "RIGHT", "RIGHT", "RIGHT"], red_cells=red)
    rows = [["Se acontecer, o que fazemos?", ""],
            ["Primeiro sinal de alerta", adverse.get("sinal") or "Por definir"],
            ["Decisão que tomamos", adverse.get("decisao") or "Por definir"],
            ["Quem decide e até quando", adverse.get("quem_decide") or "Por definir"]]
    pdf.grid(rows, widths=[1.4, 3.6], first_column_bold=True)

    pending_table(pdf, data, title="Dados de 2026 por confirmar")


# Documents

def build(markdown: str, destination: Path, kind: str, results: dict | None = None, data: dict | None = None,
          company: str = "") -> Path:
    """kind: 'completo' (cover and full plan), 'execucao' (cover and 90 day plan) or 'uma-pagina'."""
    blocks = parse_markdown(markdown)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    company = company or (data or {}).get("empresa") or ""
    if kind == "uma-pagina":
        title = document_title(blocks, "O business plan de 2027 numa página")
        scales = [1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6, 0.55, 0.5]
        for scale in scales:
            pdf = BrandPDF(title, company, orientation="landscape", scale=scale, banner=True)
            pdf.set_margins(12, 24, 12)
            pdf.set_auto_page_break(True, margin=14)
            pdf.add_page()
            render_blocks(pdf, blocks, results, data, skip_first_title=True, first_column_bold=True)
            if pdf.page_no() == 1:
                break
        pdf.output(str(destination))
        return destination
    if kind == "completo":
        title = document_title(blocks, "Business Plan 2027")
        kicker, subtitle = "Escolher, financiar e executar", ""
    else:
        title = document_title(blocks, "Plano de execução dos primeiros 90 dias")
        kicker, subtitle = "Business Plan 2027", "Ações, responsáveis, prazos e indicadores"
    pdf = BrandPDF(title, company)
    pdf.cover(kicker, subtitle)
    pdf.add_page()
    render_blocks(pdf, blocks, results, data, skip_first_title=True)
    pdf.output(str(destination))
    return destination
