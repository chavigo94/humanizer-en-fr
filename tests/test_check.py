"""Run with: python -m unittest discover -s tests"""
import json
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check  # noqa: E402


def compare(before, after):
    return check.compare(check.normalise(before), check.normalise(after))


class ProtectedDetails(unittest.TestCase):
    def assert_changed(self, before, after, label):
        self.assertIn(label, compare(before, after)["changes"])

    def test_identical_text_passes(self):
        text = "En 2022, 27,5 % des 1 200 abonnés ont dit « oui » (Martin, 2023)."
        self.assertTrue(compare(text, text)["protected_ok"])

    def test_typography_alone_is_not_a_change(self):
        self.assertTrue(compare("Il l’a dit : 27,5\u202f% de 12\u00a0400.", "Il l'a dit : 27,5 % de 12 400.")["protected_ok"])

    def test_quote_marks_may_change_but_not_words(self):
        self.assertTrue(compare('Il dit "non merci".', "Il dit « non merci ».")["protected_ok"])
        self.assert_changed("Il dit « non merci ».", "Il dit « merci ».", "citations textuelles / quotations")

    def test_changed_number(self):
        self.assert_changed("It rose to 18,900.", "It rose to 19,800.", "nombres / numbers")

    def test_lost_percent_sign(self):
        self.assert_changed("Près de 27 % partent.", "Près de 27 partent.", "nombres / numbers")

    def test_lost_citation_and_link(self):
        self.assert_changed("It fell [12].", "It fell.", "références / citations")
        self.assert_changed("See https://example.org/a.", "See the site.", "liens / links")

    def test_changed_code(self):
        self.assert_changed("Run `rm -i`.", "Run `rm`.", "code")

    def test_list_renumbering_is_ignored(self):
        self.assertTrue(compare("1. Ouvrir\n2. Fermer", "Ouvrir, puis fermer")["protected_ok"])


class ReviewSignals(unittest.TestCase):
    def test_certainty_shift(self):
        review = compare("Cela pourrait aider.", "Cela aide.")["review"]
        self.assertTrue(any("hedges" in line for line in review))

    def test_lost_negation(self):
        review = compare("It does not work.", "It works.")["review"]
        self.assertTrue(any("negations" in line for line in review))

    def test_added_name(self):
        review = compare("Nous avons vu un client.", "Nous avons vu un client, Paul.")["review"]
        self.assertTrue(any("Paul" in line for line in review))

    def test_name_moved_to_sentence_start(self):
        self.assertEqual(compare("Hier, Paul dort.", "Paul dort, hier.")["review"], [])


    def test_title_case_heading_is_not_a_name(self):
        self.assertEqual(compare("# Un Titre En Majuscules\n\nOui.", "# Un titre\n\nOui.")["review"], [])


class Audit(unittest.TestCase):
    def test_patterns_in_both_languages(self):
        for text in ("Il est important de noter que oui.", "It's worth noting that yes."):
            self.assertIn("annonce / announcement", check.audit(text)["patterns"])

    def test_plain_text_is_clean(self):
        self.assertEqual(check.audit("Le train part à midi. Prends un pull.")["patterns"], {})

    def test_empty_text(self):
        self.assertEqual(check.audit("")["rhythm"]["words"], 0)


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check.py"), *map(str, args)], capture_output=True, encoding="utf-8"
        )

    def test_fixtures(self):
        before = ROOT / "tests" / "avant.txt"
        self.assertEqual(self.run_cli(before, ROOT / "tests" / "apres.txt").returncode, 0)
        self.assertEqual(self.run_cli(before, ROOT / "tests" / "apres_errone.txt").returncode, 1)

    def test_json_and_errors(self):
        result = self.run_cli(ROOT / "tests" / "avant.txt", "--json")
        self.assertIn("rhythm", json.loads(result.stdout))
        self.assertEqual(self.run_cli("absent.txt").returncode, 2)
        self.assertEqual(self.run_cli().returncode, 2)


class Repository(unittest.TestCase):
    def test_local_links_exist(self):
        for page in [ROOT / "SKILL.md", ROOT / "README.md", *(ROOT / "references").glob("*.md")]:
            for target in re.findall(r"\]\((?!https?://|#)([^)#\s]+)", page.read_text(encoding="utf-8")):
                self.assertTrue((page.parent / target).exists(), f"{page.name}: {target}")

    def test_announced_pattern_counts(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for name, total in (("fr.md", 42), ("en.md", 32)):
            text = (ROOT / "references" / name).read_text(encoding="utf-8")
            numbers = [int(n) for n in re.findall(r"^(\d+)\. \*\*", text, re.M)]
            self.assertEqual(numbers, list(range(1, total + 1)))
            self.assertIn(f"{total} patterns", skill)

    def test_versions_match(self):
        skill = re.search(r'version: "([^"]+)"', (ROOT / "SKILL.md").read_text(encoding="utf-8")).group(1)
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        self.assertEqual(skill, plugin)


if __name__ == "__main__":
    unittest.main()
