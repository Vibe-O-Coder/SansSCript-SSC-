# SansSCript (SSC)

SansSCript é a linguagem de movimento físico do ecossistema AssisScript. O
[FluxStyle](https://github.com/Vibe-O-Coder/FluxStyle-FS-) decide **para onde**
a apresentação de um nó vai (`target.*`); o SSC decide **como** ela chega lá,
com molas que retomam da posição e velocidade atuais quando o destino muda e
que respeitam movimento reduzido. Só roda no **AssisBrowser**, é opcional (uma
página continua válida sem física) e nunca altera layout, árvore ou semântica.

```sscr
motion CardMotion {
    spring(
        target: fs.target.offsetY,
        frequency: 4Hz,
        dampingRatio: 0.8
    ) -> presentation.offsetY;
}

bind .card to CardMotion;
```

## Estado

- **Implementação:** [`std/sanscript.assis`](std/sanscript.assis), em AssisScript,
  sem ponto flutuante: coeficientes da mola em ponto fixo, verificados contra a
  referência em [`exemplos/rascunho/spring_reference.py`](exemplos/rascunho/spring_reference.py)
  por [`tools/generate-ssc-coefficients.py`](tools/generate-ssc-coefficients.py).
  Depende do FluxStyle e do HTDL.
- **SSC 0.2:** [docs/SSC-0.2.md](docs/SSC-0.2.md): qualquer frequência e amortecimento, presets,
  canais de escala, rotação e opacidade (precisa do FluxStyle 0.3) e listas no `bind`.
  Exemplo em [`exemplos/0.2`](exemplos/0.2).
- **SSC 0.3:** [docs/SSC-0.3.md](docs/SSC-0.3.md): mundos físicos delimitados, com gravidade, paredes,
  colisão entre caixas, arrastar e arremessar. Exemplo em [`exemplos/0.3`](exemplos/0.3).
- **SSC 0.4:** [docs/SSC-0.4.md](docs/SSC-0.4.md): molas nos nove canais 3D do FluxStyle 0.5
  (`x`, `y`, `z`, `rotateX/Y/Z`, `scaleX/Y/Z`) para objetos das cenas do HTDL 0.7. Primeira etapa do SSC 1.0
  com 3D em tempo real. Exemplo em [`exemplos/0.4`](exemplos/0.4).
- **SSC 0.5:** [docs/SSC-0.5.md](docs/SSC-0.5.md): mundos físicos dentro das cenas 3D (`space: scene`), com
  gravidade em três eixos, esferas, caixas e planos fixos, arrastar e arremessar no espaço.
  Exemplo em [`exemplos/0.5`](exemplos/0.5).
- **SSC 1.0:** [docs/SSC-1.0.md](docs/SSC-1.0.md): `ssc 1.0;` congela tudo o que o 0.5 aceita (nada novo,
  nada removido; canais, campos, faixas e erros estáveis em toda 1.x).
- **Documentação da biblioteca:** [docs/BIBLIOTECA-sanscript.md](docs/BIBLIOTECA-sanscript.md).
- **Especificação (rascunho):** [referência do SSC](docs/especificacao/11-ssc-referencia.md) e
  [propostas visuais e SSC](docs/especificacao/07-propostas-visuais-e-ssc.md).
- **Exemplos:** [exemplo FS + SSC](exemplos/54_fluxstyle_sanscript.assis) e
  [rascunhos `.sscr`](exemplos/rascunho).

O nome nos rascunhos aparece como *SanSCript*; este repositório usa *SansSCript*.
A extensão de arquivo proposta é `.sscr`.

## Como este repositório se relaciona com o AssisScript

Este repositório é a fonte oficial do SSC. O AssisScript continua distribuindo
uma cópia de `std/sanscript.assis` na stdlib, sincronizada a partir daqui. Para
usar a versão deste repositório, coloque a raiz dele, a do FluxStyle e a do
HTDL no `ASSIS_PATH`, que tem prioridade sobre a stdlib:

```sh
ASSIS_PATH=/caminho/SansSCript-SSC-:/caminho/FluxStyle-FS-:/caminho/Hypertext-Div-Language-HTDL- assis run app.assis
```

## Testes

Precisam de checkouts do AssisScript, do HTDL e do FluxStyle, ao lado deste
repositório ou indicados por `ASSISSCRIPT_ROOT`, `HTDL_ROOT` e `FLUXSTYLE_ROOT`:

```sh
make -C ../AssisScript -B bin/assis
python3 tools/generate-ssc-coefficients.py --check
python3 tests/test-sanscript.py
python3 tests/test-sanscript-02.py
python3 tests/test-sanscript-03.py
python3 tests/test-sanscript-04.py
python3 tests/test-sanscript-05.py
```

A CI usa o HTDL e o FluxStyle da `main` (ou o ramo do FluxStyle com o mesmo nome do PR, quando existe). O FluxStyle é clonado com `git` direto porque o repositório dele usa objetos SHA-256, que o `actions/checkout` não aceita; veja `.github/workflows/ci.yml`.

## Licença

CC BY-NC-SA 4.0, a mesma do AssisScript.
