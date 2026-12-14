# SansSCript 0.2

Estado: implementado em [`std/sanscript.assis`](../std/sanscript.assis) e testado em
[`tests/test-sanscript-02.py`](../tests/test-sanscript-02.py). Estende a [referência 0.1](especificacao/11-ssc-referencia.md)
sem mudar nada nela: todo arquivo SSC 0.1 continua válido e se move exatamente igual.
Precisa do **FluxStyle 0.3** para os canais novos (`target.scale`, `target.rotate`, `target.opacity`).

O papel não muda: o FS decide **para onde** cada nó vai (`target.*`) e o SSC decide **como** ele chega lá
(`presentation.*`), com molas que retomam da posição e velocidade atuais, respeitam movimento reduzido e
nunca mexem em layout, árvore ou semântica. A página continua válida sem física.

Esta é a etapa "molas completas" do plano escolhido pelo Hugo em 14/12/2026. A etapa seguinte (SSC 0.3)
são os mundos físicos delimitados do documento 07: gravidade, colisão e arrastar dentro de uma região.

## Exemplo

```sscr
ssc 0.2;

preset Lift { frequency: 3.5Hz; dampingRatio: 0.7; }

motion CardMotion {
    spring(target: fs.target.offsetY, preset: Lift) -> presentation.offsetY;
    spring(target: fs.target.scale, preset: bouncy) -> presentation.scale;
    spring(target: fs.target.rotate, preset: gentle) -> presentation.rotate;
    spring(target: fs.target.opacity, frequency: 2Hz, dampingRatio: 1) -> presentation.opacity;
}

bind .card, #featured to CardMotion;
```

Com o FS correspondente ([`exemplos/0.2/cartao.fxs`](../exemplos/0.2/cartao.fxs)):

```fxs
fluxstyle 0.3;

flow Card {
    input expanded: bool = state("card.expanded", false);
    input hovered: bool = self.hovered;
    choose(expanded, -8px, 0px) -> target.offsetY;
    choose(hovered, 1.04, 1) -> target.scale;
    choose(expanded, 2deg, 0deg) -> target.rotate;
    1 -> target.opacity;
}

bind .card to Card;
```

## Cabeçalho

`ssc 0.2;` no começo do arquivo liga as extensões. Sem cabeçalho (ou com `ssc 0.1;`) vale o SSC 0.1:
`preset` no topo é `S101`, o argumento `preset:` é `S201`, os canais novos são `S203` e listas no `bind` são `S101`.

## Qualquer frequência e amortecimento

No 0.1 só 42 combinações exatas eram aceitas (`S402` fora delas). No 0.2 vale qualquer `frequency` de 0.5Hz a
10Hz e qualquer `dampingRatio` de 0.1 a 4, na resolução Q16.16. Fora dessas faixas continua `S202`.

Os coeficientes vêm do gerador inteiro canônico `ssc-gen-q28-v2` (`sanscript::generate`), sem ponto flutuante:

- usa Q28 internamente e as mesmas fórmulas para mola sub-amortecida, crítica e super-amortecida
  (séries de `cos`/`cosh` e `sin(b)/b`/`sinh(b)/b` em `u = (ωΔ)²(ζ²−1)`, e `exp(−ζωΔ)`);
- tem um espelho em Python, [`tools/ssc_generator.py`](../tools/ssc_generator.py), que reproduz cada inteiro
  bit a bit (o teste compara 629 pontos) e verifica que nenhum intermediário sai de int64;
- fica a no máximo 0,55 unidade Q16 do valor real para as mesmas entradas (1.500 pontos sorteados mais os cantos),
  ou seja, só difere do arredondamento correto perto de empates.

Nos 42 pontos da grade 0.1 a tabela congelada continua valendo (`sanscript::matrix` consulta a tabela primeiro),
então os vetores canônicos do 0.1 não mudaram. O argumento da revisão N15 continua de pé: isto não é uma
tolerância global de posição, é uma definição inteira canônica que qualquer implementação reproduz.

## Presets

```sscr
preset Soft { frequency: 3Hz; dampingRatio: 0.9; }
spring(target: fs.target.offsetX, preset: Soft) -> presentation.offsetX;
spring(target: fs.target.scale, preset: bouncy) -> presentation.scale;
```

`spring` aceita `target` mais **ou** `frequency` e `dampingRatio`, **ou** `preset`. Misturar é `S201`.

| Preset embutido | frequency | dampingRatio | Uso |
| --- | --- | --- | --- |
| `gentle` | 2Hz | 1 | Acomodar sem ultrapassar |
| `snappy` | 6Hz | 0.9 | Resposta rápida de controles |
| `bouncy` | 4Hz | 0.4 | "Pulinho" perceptível |
| `slow` | 1Hz | 1 | Movimentos grandes e calmos |

`preset Nome { frequency: ...; dampingRatio: ...; }` declara um preset da página (os dois campos, em qualquer
ordem). Pode ser usado antes de ser declarado. Nome repetido, nome de preset embutido ou palavra reservada
(`motion`, `bind`, `to`, `preset`, `ssc`) é `S205`; preset desconhecido também é `S205`. Faixas iguais às do `spring`.
Limite: 32 presets.

## Canais novos

| Lê (do FS 0.3) | Escreve (SSC) | Valor | Repouso (\|x\| e \|v\|) |
| --- | --- | --- | --- |
| `fs.target.offsetX`, `fs.target.offsetY` | `presentation.offsetX`, `presentation.offsetY` | px | 1/64 px e 0,5 px/s |
| `fs.target.scale` | `presentation.scale` | multiplicador (1 = tamanho do layout) | 1/4096 e 1/128 por s |
| `fs.target.rotate` | `presentation.rotate` | graus, sentido horário | 1/64 grau e 0,5 grau/s |
| `fs.target.opacity` | `presentation.opacity` | 0 a 1, multiplica `paint.opacity` | 1/1024 e 1/128 por s |

- Nenhum canal causa reflow: escala e rotação são em torno do centro da caixa de layout, só na composição.
- Uma mola sub-amortecida pode passar do destino. O compositor limita `presentation.opacity` a 0..1 e
  `presentation.scale` a no mínimo 0 na hora de desenhar; o estado da mola não é cortado.
- As regras do 0.1 valem para todos os canais: mesmo nome na entrada e na saída (`S203`), um produtor por
  propriedade de `presentation` por nó (`S301`) e destino precisa de produtor FS (`S302`).

## Listas no `bind`

`bind .card, #featured to CardMotion;` liga o mesmo movimento a vários seletores. Os seletores continuam
`#id` e `.classe`; os seletores completos do FS 0.2 (tipo, atributo, combinadores) são o próximo passo, para que
os dois lados usem exatamente o mesmo casamento.

## API AssisScript

- `sanscript::generate(frequency_q16, damping_q16): Matrix` e `sanscript::matrix(...)` (tabela + gerador).
- `sanscript::style_property(axis)`: eixo 1..5 → id da propriedade FS (14, 15, 27, 28, 29).
- `Motion.at(axis)` e `Motion.speed(axis)` aceitam os eixos 1 = offsetX, 2 = offsetY, 3 = scale, 4 = rotate,
  5 = opacity. `Motion.axes()` devolve a máscara dos eixos ligados e `channels()` quantos são.
- `Program.attach` lê `Style` com 29 propriedades (FS 0.3). Um `Style` de host 0.1 (15 valores) continua
  funcionando para os eixos 1 e 2.

## Limites

Os do 0.1 continuam: 64 KiB de fonte, 32 motions, 64 canais, 128 seletores ligados, passo de 1/120 s, oito passos
por amostra no máximo, quota agregada de 256 canais por página no host.
