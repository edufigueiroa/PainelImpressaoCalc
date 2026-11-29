[English](README.md) · **Français** · [Português (Brasil)](README.pt-BR.md)

# Panneau d'impression de Calc

Extension pour **LibreOffice Calc** qui apporte un panneau d'impression façon Excel, avec un aperçu en direct, et un bouton qui ajuste toutes les colonnes à la largeur de la page.

Elle fonctionne sous **Windows, macOS et Linux**, dans LibreOffice lui-même, sans rien installer d'autre. L'interface existe en **anglais, français et portugais du Brésil** et suit la langue de LibreOffice.

![Panneau d'impression avec les réglages à gauche et l'aperçu de la page à droite](docs/fr/panel.png)

## Ce qu'elle fait

- **Panneau d'impression** : les réglages sont à gauche et l'aperçu à droite, mis à jour à chaque changement. Vous choisissez l'imprimante, le nombre de copies, les pages, ce qu'il faut imprimer (feuille active, classeur entier ou sélection), le recto verso, l'assemblage, l'orientation, le papier, les marges et la mise à l'échelle. L'échelle peut être une page, toutes les colonnes, toutes les lignes, un pourcentage ou un nombre de pages.
- **Ajuster les colonnes à la largeur de la page** : en un clic, toutes les colonnes de la feuille active tiennent dans la largeur d'une page. Les autres feuilles ne changent pas.
- **Appliquer à la feuille** : enregistre les réglages dans le classeur sans imprimer, pour plus tard.

L'aperçu est généré à partir d'une copie cachée du classeur. Le fichier d'origine ne change pas, et le papier sort exactement comme à l'écran.

![Aperçu en paysage, avec des marges personnalisées et un ajustement à un nombre de pages](docs/fr/panel-landscape.png)

## Télécharger et installer

1. Téléchargez le fichier **PainelImpressaoCalc.oxt** depuis la [dernière version](https://github.com/edufigueiroa/PainelImpressaoCalc/releases/latest).
2. Dans LibreOffice, ouvrez **Outils > Extensions** (**Gestionnaire des extensions** dans les versions plus anciennes), cliquez sur **Ajouter** et choisissez le fichier.
3. Fermez puis rouvrez LibreOffice.

Les deux boutons apparaissent dans la barre standard de Calc, juste après le bouton d'aperçu :

![Boutons Panneau d'impression et Ajuster les colonnes à la largeur de la page dans la barre de Calc](docs/toolbar.png)

Le panneau est aussi dans le menu **Fichier > Panneau d'impression...**, et l'ajustement dans **Fichier > Ajuster les colonnes à la largeur de la page**.

### Configuration requise

| Système | Ce qu'il faut |
|---|---|
| Windows | LibreOffice 7.0 ou plus récent. Python est inclus. |
| macOS | LibreOffice 7.0 ou plus récent. Python est inclus. |
| Linux | LibreOffice 7.0 ou plus récent, avec le support de Python. Certaines distributions le fournissent dans un paquet séparé. |

Pour installer le support de Python sous Linux :

```sh
sudo dnf install libreoffice-pyuno                       # Fedora
sudo apt install libreoffice-script-provider-python      # Debian, Ubuntu, Mint
sudo zypper install libreoffice-pyuno                    # openSUSE
```

Les versions Flatpak et Snap de LibreOffice incluent déjà Python.

### Impression selon le système

- **Linux et macOS** : le panneau envoie le travail au service d'impression du système (CUPS). L'option recto verso apparaît quand l'imprimante la propose.
- **Windows** : le panneau imprime par LibreOffice lui-même. Pour le recto verso, activez-le dans les préférences de l'imprimante dans Windows.

Le bouton **Gérer les imprimantes** ouvre les réglages d'imprimante du système.

## Langue

Le panneau, les entrées de menu et les boutons utilisent la langue de l'interface de LibreOffice (**Outils > Options > Langues et locales > Général > Interface utilisateur**). Les langues sans traduction utilisent l'anglais, puis le français. Les variantes régionales utilisent la langue la plus proche : le français du Canada utilise le français, le portugais du Portugal utilise le portugais du Brésil.

## Mises à jour

Quand une nouvelle version sort :

1. Ouvrez **Outils > Extensions** et cliquez sur **Vérifier les mises à jour**.
2. Cliquez sur **Installer**, puis fermez et rouvrez LibreOffice.

Le bouton **Mises à jour**, en haut du panneau, recherche aussi les nouvelles versions et ouvre la fenêtre des extensions quand il y en a une.

> La version 1.1.2 ou antérieure doit être téléchargée et installée une fois avec le bouton **Ajouter**. À partir de la 1.1.3, les mises à jour apparaissent dans le gestionnaire d'extensions.

## Compatibilité testée

| Système | LibreOffice | État |
|---|---|---|
| Ubuntu 24.04 | 24.2 | Version 1.3.0, dans les trois langues : installation, menus, boutons, aperçu et application à la feuille (test automatisé, sans imprimante physique) |
| Fedora Linux (KDE) | 26.2 | Version 1.2.0 : aperçu, impression, application à la feuille et mises à jour |
| Windows | — | Version 1.3.0 : fonctionne (testé par DaidojiKaneda) |
| macOS | — | Pas encore testé |

Si vous l'utilisez sous macOS, racontez le résultat dans les [Issues](https://github.com/edufigueiroa/PainelImpressaoCalc/issues).

## Ajouter une langue

1. Copiez `extension/i18n/en.json` dans un fichier portant le code de la langue, par exemple `extension/i18n/de.json` ou `extension/i18n/es-MX.json`.
2. Traduisez les textes. Gardez les clés et les mots entre accolades (`{count}`, `{printer}`...) tels quels. Les textes finissant par `.one` et `.other` sont le singulier et le pluriel.
3. Dans `"_meta"`, indiquez `"decimal_separator"` et `"plural_one"` : les nombres qui prennent le singulier (`[1]` en anglais, `[0, 1]` en français).
4. Lancez `python3 build.py`. Il signale les clés manquantes et les variables incorrectes. Les textes manquants s'affichent en anglais.

Rien d'autre n'est nécessaire : la génération ajoute la nouvelle langue aux menus, aux boutons et à la description de l'extension.

## Développement

```
extension/
  i18n/*.json                         textes de chaque langue (en.json est la référence)
  python/print_panel.py               panneau et commandes (s'exécute dans LibreOffice)
  python/pythonpath/print_panel_i18n.py  chargement des traductions
  META-INF/manifest.xml
  icons/                              dessinées par build.py
templates/
  Addons.xcu                          menu Fichier et boutons de la barre de Calc
  description.xml                     nom, version et adresse des mises à jour
  update.xml                          dernière version, lue par le gestionnaire d'extensions
build.py                              vérifie les traductions et génère dist/PainelImpressaoCalc.oxt
check_translations.py                 contrôle des traductions (aussi lancé par build.py)
tests/                                tests unitaires : python3 -m unittest discover -s tests
install.sh                            génère et installe dans LibreOffice (Linux et macOS, LibreOffice fermé)
docs/                                 images des README
```

Le panneau n'utilise que ce qui est fourni avec LibreOffice :

- Les fenêtres sont celles de LibreOffice.
- L'aperçu est un PDF de la copie cachée, ouvert dans Draw et converti en image.
- La liste des imprimantes vient de CUPS ou de LibreOffice.

Pour publier une nouvelle version :

1. Changez `VERSION` dans `extension/python/print_panel.py`. C'est le seul endroit : `build.py` la recopie dans `description.xml` et `update.xml`.
2. Générez le paquet et publiez :

```sh
python3 build.py
git commit -am "Version X.Y.Z" && git push
gh release create vX.Y.Z dist/PainelImpressaoCalc.oxt --title "vX.Y.Z" --notes "..."
```

`update.xml` doit être sur GitHub avant la publication, car c'est lui qui prévient LibreOffice. GitHub peut mettre quelques minutes à afficher la nouvelle version.

## Crédits

Créé par edufigueiroa. Traductions anglaise et française et système de traduction (version 1.3.0, la première version multilingue) : DaidojiKaneda.
