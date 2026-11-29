"""Tests for the translation module and the translation checker. Run: python3 -m unittest"""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "extension" / "python" / "pythonpath")]

import check_translations  # noqa: E402
import print_panel_i18n as i18n  # noqa: E402

I18N = str(ROOT / "extension" / "i18n")


class FallbackTest(unittest.TestCase):
    def test_language_chain(self):
        available = ["en", "fr", "pt-BR"]
        self.assertEqual(i18n.candidates("pt-BR", available), ["pt-BR", "en", "fr"])
        self.assertEqual(i18n.candidates("pt_PT.UTF-8", available), ["pt-BR", "en", "fr"])
        self.assertEqual(i18n.candidates("fr-CA", available), ["fr", "en"])
        self.assertEqual(i18n.candidates("en-US", available), ["en", "fr"])
        self.assertEqual(i18n.candidates("de-DE", available), ["en", "fr"])
        self.assertEqual(i18n.candidates("", available), ["en", "fr"])

    def test_unknown_language_uses_english(self):
        self.assertEqual(i18n.Translator(I18N, "de-DE").t("button.close"), "Close")

    def test_each_language(self):
        self.assertEqual(i18n.Translator(I18N, "fr-FR").t("button.close"), "Fermer")
        self.assertEqual(i18n.Translator(I18N, "pt-BR").t("button.close"), "Fechar")

    def test_missing_key_falls_back_to_english_then_french(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        for code, table in {"en": {"a": "A en"}, "fr": {"a": "A fr", "b": "B fr"}, "pt-BR": {}}.items():
            pathlib.Path(folder, f"{code}.json").write_text(json.dumps(table), encoding="utf-8")
        translator = i18n.Translator(folder, "pt-BR")
        self.assertEqual(translator.t("a"), "A en")
        self.assertEqual(translator.t("b"), "B fr")
        self.assertEqual(translator.t("c"), "c")


    def test_folder_found_without_libreoffice(self):
        folder = pathlib.Path(i18n.i18n_folder(None, "unknown.extension")).resolve()
        self.assertEqual(folder, pathlib.Path(I18N).resolve())


class FormatTest(unittest.TestCase):
    def test_placeholders(self):
        self.assertEqual(i18n.Translator(I18N, "en").t("status.page", page=2, total=5), "Page 2 of 5")

    def test_plurals(self):
        fr, pt, en = (i18n.Translator(I18N, code) for code in ("fr", "pt-BR", "en"))
        self.assertEqual([fr.tn("status.pages", n) for n in (0, 1, 2)], ["0 page", "1 page", "2 pages"])
        self.assertEqual([pt.tn("status.pages", n) for n in (0, 1, 2)], ["0 páginas", "1 página", "2 páginas"])
        self.assertEqual([en.tn("status.pages", n) for n in (0, 1, 2)], ["0 pages", "1 page", "2 pages"])

    def test_numbers(self):
        fr, en = i18n.Translator(I18N, "fr"), i18n.Translator(I18N, "en")
        self.assertEqual(fr.number(29.7), "29,7")
        self.assertEqual(fr.number(21.0), "21")
        self.assertEqual(fr.number(20.0, 1, fixed=True), "20,0")
        self.assertEqual(en.number(21.59), "21.59")


class CheckerTest(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        for path in pathlib.Path(I18N).glob("*.json"):
            shutil.copy(path, self.folder)
        self.original = check_translations.I18N
        check_translations.I18N = self.folder
        self.addCleanup(setattr, check_translations, "I18N", self.original)

    def edit(self, code, change):
        path = self.folder / f"{code}.json"
        table = json.loads(path.read_text(encoding="utf-8"))
        change(table)
        path.write_text(json.dumps(table, ensure_ascii=False), encoding="utf-8")

    def test_current_files_pass(self):
        errors, warnings = check_translations.check()
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_missing_english_key_is_an_error(self):
        self.edit("en", lambda t: t.pop("button.close"))
        self.assertIn('en.json: missing key "button.close"', check_translations.check()[0])

    def test_unused_key_is_an_error(self):
        self.edit("en", lambda t: t.update({"button.nothing": "x"}))
        self.assertIn('en.json: key "button.nothing" is not used', check_translations.check()[0])

    def test_wrong_placeholder_is_an_error(self):
        self.edit("fr", lambda t: t.update({"status.page": "Page {pag} sur {total}"}))
        self.assertTrue(any('"status.page"' in e for e in check_translations.check()[0]))

    def test_placeholder_without_value_in_code_is_an_error(self):
        self.edit("en", lambda t: t.update({"status.sent": "Sent to {printer} at {time}."}))
        self.edit("fr", lambda t: t.update({"status.sent": "Envoyé à {printer} à {time}."}))
        self.edit("pt-BR", lambda t: t.update({"status.sent": "Enviado para {printer} às {time}."}))
        self.assertTrue(any('"status.sent" needs a value for [\'time\']' in e for e in check_translations.check()[0]))

    def test_missing_translation_is_a_warning(self):
        self.edit("fr", lambda t: t.pop("button.close"))
        errors, warnings = check_translations.check()
        self.assertEqual(errors, [])
        self.assertIn('fr.json: missing key "button.close" (English is shown)', warnings)


if __name__ == "__main__":
    unittest.main()
