# The Machine: tradução para português do Brasil

Patch de tradução, feito por fã e gratuito, para **The Machine** (Game Boy Color), de Ben Jelter, publicado pela Incube8 Games.

> **Este repositório não contém o jogo.** Você precisa da sua própria cópia. Compre na [Incube8 Games](https://incube8games.com/products/the-machine-gbc-digital-edition) ou conheça o jogo na [página do autor](https://benjelter.itch.io/the-machine).

Projeto não oficial, sem vínculo com Ben Jelter ou a Incube8 Games. O jogo, seus textos e sua arte pertencem aos respectivos donos. Se você é um deles e quer alguma mudança ou a retirada do projeto, abra uma issue.

## Como aplicar

1. Baixe `The Machine PT-BR.bps` na pasta [`patch`](patch).
2. Abra um aplicador de patches BPS, como o [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) (roda no navegador) ou o Floating IPS.
3. Escolha a sua ROM original e o patch, e salve o resultado.

Comece um jogo novo: saves da versão em inglês não foram testados.

Também dá para aplicar com Python 3:

```
python ferramentas/bps.py aplicar "original.gbc" "patch/The Machine PT-BR.bps" "traduzido.gbc"
```

### ROM esperada

| | Original | Traduzida |
|---|---|---|
| Tamanho | 2.097.152 bytes | 2.097.152 bytes |
| CRC32 | `DA01EB3E` | `E4A664AD` |
| SHA-1 | `cd9a27077ba7ed49d2f2878577cb6ff005d6f785` | `879b560c4de4d6315e891dfb279325928b7a32eb` |

O patch recusa qualquer outra ROM. Se a sua for outra versão do jogo, abra uma issue com o CRC32 dela. **Não envie a ROM.**

## Situação

- 7.708 textos traduzidos, com acentos, e boa parte das telas gráficas.
- Conferência automática de tamanho das falas e ponteiros, mais 262 cenas abertas em emulador. **Ainda não foi jogado do início ao fim.**
- Ainda em inglês: logo e "PRESS START", fachadas, GAME OVER e placares, alguns carimbos, cartazes e botões.

Tradução e revisão feitas com IA (Claude). Achou uma fala estranha? Abra uma issue com um print.

## Gerar o patch a partir dos textos

Precisa de Python 3. Coloque a sua ROM em `rom/original.gbc` (a pasta é ignorada pelo Git), edite `traducao/pt-br.txt` e rode, a partir da raiz:

```
python -X utf8 ferramentas/check.py
python -X utf8 ferramentas/mkrom.py rom/traduzido.gbc
python -X utf8 ferramentas/verify.py rom/traduzido.gbc
python ferramentas/bps.py criar rom/original.gbc rom/traduzido.gbc "patch/The Machine PT-BR.bps"
```

O estilo e o glossário estão em [`traducao/GUIA.md`](traducao/GUIA.md) (com spoilers).

---

## English

Free, unofficial Brazilian Portuguese fan translation patch for **The Machine** (Game Boy Color) by Ben Jelter, published by Incube8 Games. **No game files are included**: you need your own copy ([buy it here](https://incube8games.com/products/the-machine-gbc-digital-edition)). Apply the `.bps` file to the ROM with the checksum above. Translated with AI assistance (Claude). Not yet played start to finish. Rights holders: open an issue for any change or takedown request.
