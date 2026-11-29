**English** · [Français](README.fr.md) · [Português (Brasil)](README.pt-BR.md)

# Calc Print Panel

An extension for **LibreOffice Calc** that brings an Excel-style print panel with a live preview, and a button that fits all columns to the width of the page.

It works on **Windows, macOS and Linux**, inside LibreOffice itself, with nothing else to install. The interface is available in **English, French and Brazilian Portuguese** and follows the language of LibreOffice.

![Print panel with the settings on the left and the page preview on the right](docs/en/panel.png)

## What it does

- **Print panel**: settings on the left, preview on the right, updated on every change. You choose the printer, copies, pages, what to print (current sheet, whole workbook or selection), two-sided printing, collation, orientation, paper, margins and scaling. Scaling can be one page, all columns, all rows, a percentage or a number of pages.
- **Fit columns to page width**: in one click, all columns of the current sheet fit the width of one page. Other sheets are not changed.
- **Apply to sheet**: saves the settings in the spreadsheet without printing, for later use.

The preview is made from a hidden copy of the spreadsheet. The original file is not changed, and the paper comes out exactly as shown on screen.

![Landscape preview with custom margins and fit to pages](docs/en/panel-landscape.png)

## Download and install

1. Download **PainelImpressaoCalc.oxt** from the [latest release](https://github.com/edufigueiroa/PainelImpressaoCalc/releases/latest).
2. In LibreOffice, open **Tools > Extensions** (called **Extension Manager** in older versions), click **Add** and choose the file.
3. Close and reopen LibreOffice.

The two buttons appear in Calc's standard toolbar, right after the print preview button:

![Print Panel and Fit Columns to Page Width buttons in the Calc toolbar](docs/toolbar.png)

The panel is also in the **File > Print Panel...** menu, and the fitting command in **File > Fit Columns to Page Width**.

### Requirements

| System | What you need |
|---|---|
| Windows | LibreOffice 7.0 or newer. Python is included. |
| macOS | LibreOffice 7.0 or newer. Python is included. |
| Linux | LibreOffice 7.0 or newer, with Python support. Some distributions ship it as a separate package. |

To install Python support on Linux:

```sh
sudo dnf install libreoffice-pyuno                       # Fedora
sudo apt install libreoffice-script-provider-python      # Debian, Ubuntu, Mint
sudo zypper install libreoffice-pyuno                    # openSUSE
```

The Flatpak and Snap versions of LibreOffice already include Python.

### Printing on each system

- **Linux and macOS**: the panel sends the job through the system print service (CUPS). The two-sided option appears when the printer supports it.
- **Windows**: the panel prints through LibreOffice itself. For two-sided printing, turn it on in the printer preferences in Windows.

The **Manage printers** button opens the system printer settings.

## Language

The panel, the menu entries and the buttons use the LibreOffice interface language (**Tools > Options > Languages and Locales > General > User interface**). Languages without a translation use English, then French. Regional variants use the closest language: French (Canada) uses French, Portuguese (Portugal) uses Brazilian Portuguese.

## Updates

When a new version comes out:

1. Open **Tools > Extensions** and click **Check for Updates**.
2. Click **Install**, then close and reopen LibreOffice.

The **Updates** button at the top of the panel also looks for new versions and opens the extensions window when there is one.

> Version 1.1.2 or older must be downloaded and installed once with the **Add** button. From 1.1.3 on, updates appear in the Extension Manager.

## Tested compatibility

| System | LibreOffice | Status |
|---|---|---|
| Ubuntu 24.04 | 24.2 | Version 1.3.0, in the three languages: installation, menus, buttons, preview and apply to sheet (automated test, without a physical printer) |
| Fedora Linux (KDE) | 26.2 | Version 1.2.0: preview, printing, apply to sheet and updates |
| Windows | — | Version 1.3.0: works (tested by DaidojiKaneda) |
| macOS | — | Not tested yet |

If you use it on macOS, please report the result in [Issues](https://github.com/edufigueiroa/PainelImpressaoCalc/issues).

## Adding a language

1. Copy `extension/i18n/en.json` to a file named after the language code, for example `extension/i18n/de.json` or `extension/i18n/es-MX.json`.
2. Translate the texts. Keep the keys and the words between braces (`{count}`, `{printer}`...) unchanged. Texts ending in `.one` and `.other` are the singular and plural forms.
3. In `"_meta"`, set `"decimal_separator"` and `"plural_one"`: the numbers that use the singular form (`[1]` in English, `[0, 1]` in French).
4. Run `python3 build.py`. It reports missing keys and wrong placeholders. Missing texts show in English.

Nothing else is needed: the build adds the new language to the menus, the buttons and the extension description.

## Development

```
extension/
  i18n/*.json                         texts of each language (en.json is the reference)
  python/print_panel.py               panel and commands (runs inside LibreOffice)
  python/pythonpath/print_panel_i18n.py  loading of the translations
  META-INF/manifest.xml
  icons/                              drawn by build.py
templates/
  Addons.xcu                          File menu and Calc toolbar buttons
  description.xml                     extension name, version and update address
  update.xml                          latest version, read by the Extension Manager
build.py                              checks the translations and builds dist/PainelImpressaoCalc.oxt
check_translations.py                 translation checks (also run by build.py)
tests/                                unit tests: python3 -m unittest discover -s tests
install.sh                            builds and installs into LibreOffice (Linux and macOS, LibreOffice closed)
docs/                                 images for the READMEs
```

The panel only uses what comes with LibreOffice:

- The windows are LibreOffice's own.
- The preview is a PDF of the hidden copy, opened in Draw and turned into an image.
- The printer list comes from CUPS or from LibreOffice.

To release a new version:

1. Change `VERSION` in `extension/python/print_panel.py`. It is the only place: `build.py` copies it into `description.xml` and `update.xml`.
2. Build the package and publish:

```sh
python3 build.py
git commit -am "Version X.Y.Z" && git push
gh release create vX.Y.Z dist/PainelImpressaoCalc.oxt --title "vX.Y.Z" --notes "..."
```

`update.xml` must be on GitHub before the release, because it is what tells LibreOffice about the new version. GitHub may take a few minutes to show it.

## Credits

Created by edufigueiroa. English and French translations and the translation system (version 1.3.0, the first multilingual version): DaidojiKaneda.
