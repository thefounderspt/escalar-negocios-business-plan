"""Installer and package integrity. Standard library only."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from support import ROOT, load

installer = load("installer", "scripts/install.py")
verifier = load("verifier", "scripts/verify_package.py")
SKILL_FILE = ".agents/skills/escalar-business-plan/SKILL.md"


class Install(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.destination = Path(self.temporary.name) / "plano com espaços e acentos á"

    def test_installs_skill_bridge_record_and_folders(self):
        result = installer.install(self.destination)
        self.assertGreater(result["ficheiros_criados"], 25)
        self.assertEqual((self.destination / SKILL_FILE).read_bytes(),
                         (ROOT / "skills/escalar-business-plan/SKILL.md").read_bytes())
        for relative in ("AGENTS.md", "CLAUDE.md", "REGISTO.md", ".gitignore",
                         ".claude/skills/escalar-business-plan/SKILL.md",
                         ".agents/skills/escalar-business-plan/scripts/bp.py",
                         ".agents/skills/escalar-business-plan/assets/financial-plan-services.xlsx",
                         ".agents/skills/escalar-business-plan/assets/financial-plan-industry.xlsx",
                         ".agents/skills/escalar-business-plan/assets/escalar-logo.png",
                         ".agents/skills/escalar-business-plan/references/10-closing.md"):
            self.assertTrue((self.destination / relative).is_file(), relative)
        for folder in ("dados", "entregaveis"):
            self.assertTrue((self.destination / folder).is_dir(), folder)
        self.assertFalse((self.destination / ".git").exists())
        marker = json.loads((self.destination / installer.MARKER).read_text(encoding="utf-8"))
        self.assertEqual(marker, {"package": installer.PACKAGE_ID, "version": installer.VERSION})
        # The ignore file keeps the mentee's record private and is installed under its real name.
        self.assertEqual((self.destination / ".gitignore").read_bytes(),
                         (ROOT / "templates/workspace/gitignore").read_bytes())
        self.assertFalse((self.destination / "gitignore").exists())

    def test_source_workbooks_are_copied_byte_for_byte(self):
        installer.install(self.destination)
        for name in ("financial-plan-services.xlsx", "financial-plan-industry.xlsx"):
            relative = f"skills/escalar-business-plan/assets/{name}"
            self.assertEqual((self.destination / ".agents" / relative).read_bytes(), (ROOT / relative).read_bytes())

    def test_reinstall_keeps_record_and_data(self):
        installer.install(self.destination)
        record = self.destination / "REGISTO.md"
        record.write_text("# Decisões reais\nBloco 1 confirmado pelo empresário\n", encoding="utf-8")
        (self.destination / "dados/modelo-financeiro.json").write_text('{"tipo": "servicos"}', encoding="utf-8")
        result = installer.install(self.destination)
        self.assertEqual(result["ficheiros_criados"], 0)
        self.assertIn("Decisões reais", record.read_text(encoding="utf-8"))
        self.assertEqual((self.destination / "dados/modelo-financeiro.json").read_text(encoding="utf-8"),
                         '{"tipo": "servicos"}')

    def test_refuses_folder_that_is_not_a_project(self):
        self.destination.mkdir()
        (self.destination / "AGENTS.md").write_text("instruções anteriores", encoding="utf-8")
        with self.assertRaises(ValueError):
            installer.install(self.destination)
        self.assertFalse((self.destination / installer.MARKER).exists())
        self.assertEqual((self.destination / "AGENTS.md").read_text(encoding="utf-8"), "instruções anteriores")

    def test_refuses_folder_of_another_package(self):
        self.destination.mkdir()
        (self.destination / installer.MARKER).write_text('{"package": "outro", "version": "1.0.0"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            installer.install(self.destination)

    def test_refuses_destination_inside_the_package(self):
        with self.assertRaises(ValueError):
            installer.install(ROOT / "work" / "dentro")
        self.assertFalse((ROOT / "work").exists())

    def test_changed_package_file_stops_before_writing_anything(self):
        installer.install(self.destination)
        skill = self.destination / SKILL_FILE
        skill.write_text("alterado", encoding="utf-8")
        (self.destination / "CLAUDE.md").unlink()
        with self.assertRaises(ValueError):
            installer.install(self.destination)
        self.assertEqual(skill.read_text(encoding="utf-8"), "alterado")
        self.assertFalse((self.destination / "CLAUDE.md").exists())

    def test_update_replaces_the_skill_and_keeps_the_mentee_work(self):
        installer.install(self.destination)
        skill = self.destination / SKILL_FILE
        skill.write_text("versão antiga", encoding="utf-8")
        record = self.destination / "REGISTO.md"
        record.write_text("# Decisões reais\n", encoding="utf-8")
        (self.destination / "entregaveis/plano.txt").write_text("entregue", encoding="utf-8")
        marker = self.destination / installer.MARKER
        marker.write_text(json.dumps({"package": installer.PACKAGE_ID, "version": "0.9.0"}), encoding="utf-8")

        with self.assertRaises(ValueError):
            installer.install(self.destination)
        self.assertEqual(skill.read_text(encoding="utf-8"), "versão antiga")

        result = installer.install(self.destination, update=True)
        self.assertEqual(result["ficheiros_atualizados"], 1)
        self.assertEqual(skill.read_bytes(), (ROOT / "skills/escalar-business-plan/SKILL.md").read_bytes())
        self.assertEqual(record.read_text(encoding="utf-8"), "# Decisões reais\n")
        self.assertEqual((self.destination / "entregaveis/plano.txt").read_text(encoding="utf-8"), "entregue")
        self.assertEqual(json.loads(marker.read_text(encoding="utf-8"))["version"], installer.VERSION)

    def test_libraries_match_the_requirements_file(self):
        listed = [line.strip() for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
                  if line.strip()]
        self.assertEqual(listed, list(installer.LIBRARIES))


class Package(unittest.TestCase):
    def test_package_is_complete_and_clean(self):
        self.assertEqual(verifier.verify(), [])

    def test_verifier_catches_banned_characters_and_broken_links(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "skills" / "x").mkdir(parents=True)
            (root / "skills" / "x" / "SKILL.md").write_text(
                "---\nname: x\ndescription: teste\n---\nUm travessão \u2014 aqui e [ligação](falta.md).\n",
                encoding="utf-8")
            problems = verifier.verify(root)
        self.assertTrue(any("travessão" in problem for problem in problems))
        self.assertTrue(any("falta.md" in problem for problem in problems))

    def test_one_prompt_install_points_at_setup(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("https://github.com/thefounderspt/escalar-negocios-business-plan", readme)
        self.assertIn("Lê o SETUP.md", readme)
        setup = (ROOT / "SETUP.md").read_text(encoding="utf-8")
        self.assertIn("python scripts/install.py --dest", setup)

    def test_every_block_reference_names_its_source_slides(self):
        references = ROOT / "skills/escalar-business-plan/references"
        for path in sorted(references.glob("[01][0-9]-*.md")):
            self.assertRegex(path.read_text(encoding="utf-8"), r"Fonte: .*diapositivos \d+ a \d+", path.name)


if __name__ == "__main__":
    unittest.main()
