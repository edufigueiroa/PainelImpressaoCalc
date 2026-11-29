[English](README.md) · [Français](README.fr.md) · **Português (Brasil)**

# Painel de impressão do Calc

Extensão para o **LibreOffice Calc** que traz o painel de impressão do Excel, com prévia em tempo real, e um botão para ajustar todas as colunas à largura da página.

Funciona em **Windows, macOS e Linux**, dentro do próprio LibreOffice, sem instalar mais nada. A interface está em **inglês, francês e português do Brasil** e segue o idioma do LibreOffice.

![Painel de impressão com as configurações à esquerda e a prévia da página à direita](docs/pt-BR/panel.png)

## O que ela faz

- **Painel de impressão**: as configurações ficam à esquerda e a prévia à direita, atualizada a cada mudança. Você escolhe impressora, cópias, páginas, o que imprimir (aba atual, pasta inteira ou seleção), frente e verso, agrupamento, orientação, papel, margens e escala. A escala pode ser uma página, todas as colunas, todas as linhas, uma porcentagem ou um número de páginas.
- **Ajustar colunas à largura da página**: com um clique, todas as colunas da aba atual cabem na largura de uma página. As outras abas não mudam.
- **Aplicar na planilha**: guarda os ajustes na planilha sem imprimir, para usar depois.

A prévia é gerada a partir de uma cópia oculta da planilha. O arquivo original não muda, e o papel sai igual ao que aparece na tela.

![Prévia em paisagem, com margens personalizadas e ajuste a páginas](docs/pt-BR/panel-landscape.png)

## Baixar e instalar

1. Baixe o arquivo **PainelImpressaoCalc.oxt** na [última versão](https://github.com/edufigueiroa/PainelImpressaoCalc/releases/latest).
2. No LibreOffice, abra **Ferramentas > Extensões** (**Gerenciador de extensões** nas versões mais antigas), clique em **Adicionar** e escolha o arquivo.
3. Feche e abra o LibreOffice de novo.

Os dois botões aparecem na barra padrão do Calc, logo depois do botão de visualizar impressão:

![Botões Painel de impressão e Ajustar colunas à largura na barra do Calc](docs/toolbar.png)

O painel também fica no menu **Arquivo > Painel de impressão...**, e o ajuste em **Arquivo > Ajustar colunas à largura da página**.

### Requisitos

| Sistema | O que precisa |
|---|---|
| Windows | LibreOffice 7.0 ou mais novo. O Python já vem junto. |
| macOS | LibreOffice 7.0 ou mais novo. O Python já vem junto. |
| Linux | LibreOffice 7.0 ou mais novo, com o suporte a Python. Algumas distribuições separam esse suporte em outro pacote. |

Para instalar o suporte a Python no Linux:

```sh
sudo dnf install libreoffice-pyuno                       # Fedora
sudo apt install libreoffice-script-provider-python      # Debian, Ubuntu, Mint
sudo zypper install libreoffice-pyuno                    # openSUSE
```

As versões Flatpak e Snap do LibreOffice já trazem o Python.

### Impressão em cada sistema

- **Linux e macOS**: o painel envia o trabalho pelo sistema de impressão (CUPS). A opção de frente e verso aparece quando a impressora tem esse recurso.
- **Windows**: o painel imprime pelo próprio LibreOffice. Para frente e verso, deixe essa opção ligada nas preferências da impressora no Windows.

O botão **Gerenciar impressoras** abre as configurações de impressora do sistema.

## Idioma

O painel, os itens de menu e os botões usam o idioma da interface do LibreOffice (**Ferramentas > Opções > Idiomas e localidades > Geral > Interface do usuário**). Idiomas sem tradução usam o inglês e depois o francês. As variantes regionais usam o idioma mais próximo: o português de Portugal usa o português do Brasil, o francês do Canadá usa o francês.

## Atualizações

Quando sair uma versão nova:

1. Abra **Ferramentas > Extensões** e clique em **Verificar atualizações**.
2. Clique em **Instalar** e depois feche e abra o LibreOffice de novo.

O botão **Atualizações**, no alto do painel, também procura versões novas e abre a janela de extensões quando há uma.

> Quem tem a versão 1.1.2 ou anterior precisa baixar e instalar a versão nova uma vez pelo botão **Adicionar**. A partir da 1.1.3, as atualizações aparecem no Gerenciador de extensões.

## Compatibilidade testada

| Sistema | LibreOffice | Situação |
|---|---|---|
| Ubuntu 24.04 | 24.2 | Versão 1.3.0, nos três idiomas: instalação, menus, botões, prévia e aplicar na planilha (teste automático, sem impressora física) |
| Fedora Linux (KDE) | 26.2 | Versão 1.2.0: prévia, impressão, aplicar na planilha e atualizações |
| Windows | — | Versão 1.3.0: funciona (testado por DaidojiKaneda) |
| macOS | — | Ainda não testado |

Se usar no macOS, conte o resultado em [Issues](https://github.com/edufigueiroa/PainelImpressaoCalc/issues).

## Adicionar um idioma

1. Copie `extension/i18n/en.json` para um arquivo com o código do idioma, por exemplo `extension/i18n/de.json` ou `extension/i18n/es-MX.json`.
2. Traduza os textos. Não mude as chaves nem as palavras entre chaves (`{count}`, `{printer}`...). Os textos que terminam em `.one` e `.other` são o singular e o plural.
3. Em `"_meta"`, informe `"decimal_separator"` e `"plural_one"`: os números que usam o singular (`[1]` em inglês, `[0, 1]` em francês).
4. Rode `python3 build.py`. Ele aponta chaves faltando e variáveis erradas. Os textos que faltarem aparecem em inglês.

Não precisa de mais nada: a geração do pacote inclui o novo idioma nos menus, nos botões e na descrição da extensão.

## Desenvolvimento

```
extension/
  i18n/*.json                         textos de cada idioma (en.json é a referência)
  python/print_panel.py               painel e comandos (roda dentro do LibreOffice)
  python/pythonpath/print_panel_i18n.py  carregamento das traduções
  META-INF/manifest.xml
  icons/                              gerados pelo build.py
templates/
  Addons.xcu                          menu Arquivo e botões da barra do Calc
  description.xml                     nome, versão e endereço das atualizações
  update.xml                          versão mais nova, lida pelo Gerenciador de extensões
build.py                              confere as traduções e gera dist/PainelImpressaoCalc.oxt
check_translations.py                 conferência das traduções (também roda no build.py)
tests/                                testes: python3 -m unittest discover -s tests
install.sh                            gera e instala no LibreOffice (Linux e macOS, com o LibreOffice fechado)
docs/                                 imagens dos README
```

O painel usa só o que vem com o LibreOffice:

- As janelas são do próprio LibreOffice.
- A prévia é um PDF da cópia oculta, aberto no Draw e convertido em imagem.
- A lista de impressoras vem do CUPS ou do LibreOffice.

Para lançar uma versão nova:

1. Mude `VERSION` em `extension/python/print_panel.py`. É o único lugar: o `build.py` copia a versão para o `description.xml` e o `update.xml`.
2. Gere o pacote e publique:

```sh
python3 build.py
git commit -am "Versão X.Y.Z" && git push
gh release create vX.Y.Z dist/PainelImpressaoCalc.oxt --title "vX.Y.Z" --notes "..."
```

O `update.xml` precisa estar no GitHub antes da release, porque é ele que avisa o LibreOffice. O GitHub pode levar alguns minutos para mostrar a versão nova.

## Créditos

Criado por edufigueiroa. Traduções para inglês e francês e sistema de tradução (versão 1.3.0, a primeira versão multilíngue): DaidojiKaneda.
