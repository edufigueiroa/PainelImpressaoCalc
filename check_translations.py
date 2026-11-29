#!/usr/bin/python3
"""Checks the translation files in extension/i18n/. Run by build.py; can also run on its own.

Errors (the build stops):
- a text key used in the code or the templates is missing from en.json (the reference file);
- a key in en.json is used nowhere;
- a translation does not have the same {placeholders} as the English text;
- a t()/tn() call in the code does not give a value for each placeholder of its text;
- a file is not valid JSON or its "_meta" entry is wrong.
Warnings: a key missing from another language (English is shown instead) or unknown to en.json.

Text keys are found in the code as t("key"), tn("key", n) (which needs key.one and key.other) and
N_("key"), and in the templates as {{key}} or {{kind:key}}.
"""
import ast
import json
import pathlib
import re
import string
import sys

ROOT = pathlib.Path(__file__).resolve().parent
I18N = ROOT / "extension" / "i18n"
REFERENCE = "en"
CODE = [ROOT / "extension" / "python" / "print_panel.py", ROOT / "build.py"]
TEMPLATES = sorted((ROOT / "templates").glob("*"))
TEMPLATE_VALUES = {"version", "extension_id", "descriptions"}   # filled by build.py, not text keys
BUILD_KEYS = {"extension.description"}                         # used directly by build.py


def used_keys():
    keys = set(BUILD_KEYS)
    for path in CODE:
        source = path.read_text(encoding="utf-8")
        keys.update(re.findall(r"""\b(?:t|N_)\(\s*["']([\w.]+)["']""", source))
        for key in re.findall(r"""\btn\(\s*["']([\w.]+)["']""", source):
            keys.update({f"{key}.one", f"{key}.other"})
    for path in TEMPLATES:
        for name in re.findall(r"\{\{([\w.:]+)\}\}", path.read_text(encoding="utf-8")):
            if name not in TEMPLATE_VALUES:
                keys.add(name.rpartition(":")[2])
    return keys


def calls_with_values():
    """(file, line, key, names of the values given) for each t("key", ...) and tn("key", n, ...)."""
    found = []
    for path in CODE:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("t", "tn")
                    and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
                names = {kw.arg for kw in node.keywords if kw.arg}
                if any(kw.arg is None for kw in node.keywords):
                    continue  # **values: cannot check
                if node.func.id == "tn":
                    names.add("count")
                    keys = [f"{node.args[0].value}.one", f"{node.args[0].value}.other"]
                else:
                    keys = [node.args[0].value]
                found += [(path.name, node.lineno, key, names) for key in keys]
    return found


def placeholders(text):
    return {field for _, field, _, _ in string.Formatter().parse(text) if field}


def check():
    errors, warnings = [], []
    tables = {}
    for path in sorted(I18N.glob("*.json")):
        try:
            tables[path.stem] = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            errors.append(f"{path.name}: invalid JSON ({error})")
    if REFERENCE not in tables:
        return errors + [f"{REFERENCE}.json is missing"], warnings

    for code, table in tables.items():
        meta = table.get("_meta", {})
        if not isinstance(meta.get("plural_one"), list) or not isinstance(meta.get("decimal_separator"), str):
            errors.append(f"{code}.json: \"_meta\" needs \"plural_one\" (list) and \"decimal_separator\" (text)")

    reference = {k: v for k, v in tables[REFERENCE].items() if k != "_meta"}
    used = used_keys()
    for key in sorted(used - reference.keys()):
        errors.append(f"{REFERENCE}.json: missing key \"{key}\"")
    for key in sorted(reference.keys() - used):
        errors.append(f"{REFERENCE}.json: key \"{key}\" is not used")
    for filename, line, key, names in calls_with_values():
        missing = placeholders(reference.get(key, "")) - names
        if missing:
            errors.append(f"{filename}:{line}: \"{key}\" needs a value for {sorted(missing)}")

    for code, table in tables.items():
        if code == REFERENCE:
            continue
        texts = {k: v for k, v in table.items() if k != "_meta"}
        for key in sorted(reference.keys() - texts.keys()):
            warnings.append(f"{code}.json: missing key \"{key}\" (English is shown)")
        for key in sorted(texts.keys() - reference.keys()):
            warnings.append(f"{code}.json: key \"{key}\" is unknown to {REFERENCE}.json")
        for key in sorted(texts.keys() & reference.keys()):
            try:
                if placeholders(texts[key]) != placeholders(reference[key]):
                    errors.append(f"{code}.json: \"{key}\" must use the placeholders "
                                  f"{sorted(placeholders(reference[key]))}")
            except ValueError as error:
                errors.append(f"{code}.json: \"{key}\": {error}")
    return errors, warnings


def main():
    errors, warnings = check()
    for line in warnings:
        print("warning:", line, file=sys.stderr)
    for line in errors:
        print("error:", line, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
