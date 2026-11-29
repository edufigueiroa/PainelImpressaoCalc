"""Translations for the print panel.

Texts live in one JSON file per language in the extension's i18n/ folder (en.json, fr.json,
pt-BR.json...). Each file maps keys to texts; texts may contain named placeholders such as
"Page {page} of {total}". The "_meta" entry holds the language's number and plural rules.

Lookup order for a key: the user's language (pt-BR), the same language without region (pt), any
other region of that language (pt-PT), then English, then French. A missing key shows as itself.

This module does not import uno, so build.py can use it to check the translation files.
"""
import json
import locale
import os

FALLBACKS = ("en", "fr")
DEFAULT_META = {"decimal_separator": ".", "plural_one": [1]}


def available_languages(folder):
    """Language codes that have a JSON file in folder, e.g. ["en", "fr", "pt-BR"]."""
    try:
        return sorted(name[:-5] for name in os.listdir(folder) if name.endswith(".json"))
    except OSError:
        return []


def load_table(folder, code):
    with open(os.path.join(folder, f"{code}.json"), encoding="utf-8") as handle:
        return json.load(handle)


def candidates(language, available):
    """Ordered language codes to try for a UI language such as "pt-BR" or "fr_CA.UTF-8"."""
    language = (language or "").split(".")[0].split("@")[0].replace("_", "-")
    by_lower = {code.lower(): code for code in available}
    base = language.split("-")[0].lower()
    order = []
    for code in (language.lower(), base):
        if code in by_lower:
            order.append(by_lower[code])
    order += [code for code in available if code.split("-")[0].lower() == base]
    order += [code for code in FALLBACKS if code in available]
    return list(dict.fromkeys(order))


class Translator:
    def __init__(self, folder, language):
        codes = candidates(language, available_languages(folder))
        self.tables = []
        for code in codes:
            try:
                self.tables.append((code, load_table(folder, code)))
            except (OSError, ValueError):
                pass
        self.language = self.tables[0][0] if self.tables else "en"
        meta = dict(DEFAULT_META)
        if self.tables:
            meta.update(self.tables[0][1].get("_meta", {}))
        self.meta = meta

    def lookup(self, key):
        for _code, table in self.tables:
            text = table.get(key)
            if isinstance(text, str):
                return text
        return key

    def t(self, key, **values):
        """Text for key, with {placeholders} filled from values."""
        text = self.lookup(key)
        if values:
            try:
                return text.format(**values)
            except (KeyError, IndexError, ValueError):
                return text
        return text

    def tn(self, key, count, **values):
        """Text for key.one or key.other depending on count (available as {count})."""
        form = "one" if count in self.meta.get("plural_one", [1]) else "other"
        return self.t(f"{key}.{form}", count=count, **values)

    def number(self, value, decimals=2, fixed=False):
        """Number with the language's decimal separator: 29.7 -> "29,7" in French.

        Trailing zeros are dropped unless fixed is true ("20,0")."""
        text = f"{value:.{decimals}f}"
        if not fixed and "." in text:
            text = text.rstrip("0").rstrip(".")
        return text.replace(".", self.meta.get("decimal_separator", "."))


def ui_language(ctx):
    """LibreOffice user interface language, e.g. "pt-BR"; the system language if not set."""
    try:
        provider = ctx.ServiceManager.createInstanceWithContext(
            "com.sun.star.configuration.ConfigurationProvider", ctx)
        import uno  # only inside LibreOffice
        arg = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
        arg.Name, arg.Value = "nodepath", "/org.openoffice.Setup/L10N"
        access = provider.createInstanceWithArguments("com.sun.star.configuration.ConfigurationAccess", (arg,))
        value = access.getByName("ooLocale")
        if value:
            return value
    except Exception:  # noqa: BLE001
        pass
    for name in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(name, "").split(":")[0]
        if value and value not in ("C", "POSIX"):
            return value
    try:
        return locale.getlocale()[0] or ""
    except ValueError:
        return ""


def i18n_folder(ctx, extension_id):
    """Path of the extension's i18n/ folder.

    Asks LibreOffice where the extension is installed; if that fails, uses the folder next to
    this module (python/pythonpath/ -> i18n/)."""
    try:
        import uno  # only inside LibreOffice
        provider = ctx.getValueByName("/singletons/com.sun.star.deployment.PackageInformationProvider")
        location = provider.getPackageLocation(extension_id)
        if location:
            folder = os.path.join(uno.fileUrlToSystemPath(location), "i18n")
            if os.path.isdir(folder):
                return folder
    except Exception:  # noqa: BLE001
        pass
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir, "i18n")


def load(ctx, extension_id):
    return Translator(i18n_folder(ctx, extension_id), ui_language(ctx))
