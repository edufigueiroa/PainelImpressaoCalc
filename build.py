#!/usr/bin/python3
"""Builds dist/PainelImpressaoCalc.oxt.

- checks the translation files (check_translations.py) and stops on errors;
- draws the toolbar icons;
- fills templates/Addons.xcu and templates/description.xml with the texts of every language in
  extension/i18n/ and the version from VERSION in extension/python/print_panel.py;
- rewrites update.xml (repository root) with that version;
- zips extension/ together with the generated files.
"""
import json
import pathlib
import re
import sys
import zipfile
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw

import check_translations

ROOT = pathlib.Path(__file__).resolve().parent
SOURCE = ROOT / "extension"
TEMPLATES = ROOT / "templates"
I18N = SOURCE / "i18n"
OUTPUT = ROOT / "dist" / "PainelImpressaoCalc.oxt"
DEFAULT_LANGUAGE = "en"      # used for texts without a language and listed first
INK = (37, 99, 235, 255)
PAPER = (255, 255, 255, 255)
LINE = (70, 78, 92, 255)


def draw_icon(kind, size):
    scale = 8
    side = size * scale
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    u = side / 16
    draw.rectangle((3 * u, 1 * u, 13 * u, 15 * u), fill=PAPER, outline=LINE, width=max(1, round(u * .8)))
    if kind == "fit_width":
        y = 8 * u
        draw.line((1 * u, y, 15 * u, y), fill=INK, width=round(u * 1.3))
        draw.polygon(((0, y), (3.2 * u, y - 2.4 * u), (3.2 * u, y + 2.4 * u)), fill=INK)
        draw.polygon(((16 * u, y), (12.8 * u, y - 2.4 * u), (12.8 * u, y + 2.4 * u)), fill=INK)
    else:
        for row in (4, 7, 10):
            draw.line((5 * u, row * u, 11 * u, row * u), fill=LINE, width=round(u * .7))
        draw.ellipse((7 * u, 7 * u, 14 * u, 14 * u), outline=INK, width=round(u * 1.2))
        draw.line((12.8 * u, 12.8 * u, 15.6 * u, 15.6 * u), fill=INK, width=round(u * 1.4))
    return image.resize((size, size), Image.Resampling.LANCZOS)


def module_constant(name):
    text = (SOURCE / "python" / "print_panel.py").read_text(encoding="utf-8")
    return re.search(rf'^{name} = "([^"]+)"', text, re.M).group(1)


def load_languages():
    """{code: texts}, with the default language first."""
    codes = sorted((p.stem for p in I18N.glob("*.json")), key=lambda c: (c != DEFAULT_LANGUAGE, c))
    return {code: json.loads((I18N / f"{code}.json").read_text(encoding="utf-8")) for code in codes}


def text(languages, code, key):
    """Text of key in a language, falling back to the default language."""
    return languages[code].get(key) or languages[DEFAULT_LANGUAGE][key]


def fill(template, values, languages):
    """Replaces {{name}} with values[name] and {{key}} with one <value xml:lang> per language."""
    def replace(match):
        name = match.group(1)
        if name in values:
            return values[name]
        kind, _, key = name.rpartition(":")
        if kind == "names":
            return "\n".join(f'    <name lang="{code}">{escape(text(languages, code, key))}</name>'
                             for code in languages)
        if kind == "publisher":
            url = "https://github.com/edufigueiroa/PainelImpressaoCalc"
            return "\n".join(f'    <name xlink:href="{url}" lang="{code}">{escape(text(languages, code, key))}</name>'
                             for code in languages)
        # Addons.xcu: LibreOffice falls back to en-US when the UI language has no text.
        return "".join(f'<value xml:lang="{"en-US" if code == "en" else code}">{escape(text(languages, code, key))}</value>'
                       for code in languages)
    return re.sub(r"\{\{([\w.:]+)\}\}", replace, template)


def main():
    if check_translations.main():
        sys.exit("Fix the translation errors above.")
    icons = SOURCE / "icons"
    icons.mkdir(exist_ok=True)
    for kind in ("panel", "fit_width"):
        for size in (16, 26):
            draw_icon(kind, size).save(icons / f"{kind}_{size}.png")

    languages = load_languages()
    values = {
        "version": module_constant("VERSION"),
        "extension_id": module_constant("EXTENSION_ID"),
        "descriptions": "\n".join(f'    <src lang="{code}" xlink:href="description/{code}.txt"/>' for code in languages),
    }
    generated = {
        "Addons.xcu": fill((TEMPLATES / "Addons.xcu").read_text(encoding="utf-8"), values, languages),
        "description.xml": fill((TEMPLATES / "description.xml").read_text(encoding="utf-8"), values, languages),
    }
    for code in languages:
        generated[f"description/{code}.txt"] = text(languages, code, "extension.description") + "\n"
    update = fill((TEMPLATES / "update.xml").read_text(encoding="utf-8"), values, languages)
    (ROOT / "update.xml").write_text(update, encoding="utf-8")

    OUTPUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in sorted(generated.items()):
            archive.writestr(name, content.encode("utf-8"))
        for path in sorted(SOURCE.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                archive.write(path, path.relative_to(SOURCE).as_posix())
    print(OUTPUT)


if __name__ == "__main__":
    main()
