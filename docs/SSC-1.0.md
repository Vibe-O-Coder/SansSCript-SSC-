# SansSCript 1.0

Estado: implementado em [`std/sanscript.assis`](../std/sanscript.assis), testado em
[`tests/test-sanscript-10.py`](../tests/test-sanscript-10.py) (a suíte do 0.5 roda de novo com o cabeçalho 1.0).
Fecha o plano "FluxStyle e SansSCript 1.0: 3D em tempo real", junto com o [FluxStyle 1.0](https://github.com/Vibe-O-Coder/FluxStyle-FS-/blob/main/docs/FS-1.0.md).

```ssc
ssc 1.0;
```

## O que a 1.0 promete

- **Nada novo, nada removido.** `ssc 1.0;` aceita exatamente o que `ssc 0.5;` aceita, e tudo se move igual, bit a bit.
  Os arquivos 0.1 a 0.5 continuam válidos e iguais.
- **Estável.** Canais, campos, faixas, códigos de erro, limites e o passo fixo desta página não mudam em nenhuma 1.x.
  Uma 1.x só acrescenta, sempre atrás de um cabeçalho novo (`ssc 1.1;`).
- **O papel não muda:** o FluxStyle decide para onde cada nó vai; o SansSCript decide como ele chega lá (molas) ou
  como ele cai, quica e para (mundos). Nunca mexe em layout, árvore ou semântica, respeita movimento reduzido e não
  expõe posições nem velocidades ao programa da página. O script AssisWeb só fica sabendo que um mundo parou
  (`scene.onRest`).
- Cabeçalho desconhecido (`ssc 0.6;`, `1.1;`, `2.0;`) é `S101`.

## Onde está cada parte

| Parte | Desde | Referência |
| --- | --- | --- |
| `motion`, `spring(...)`, `bind`, repouso, movimento reduzido, canais `offsetX/Y` | 0.1 | [referência 0.1](especificacao/11-ssc-referencia.md) |
| Qualquer frequência e amortecimento, presets, canais `scale`, `rotate`, `opacity`, listas no `bind` | 0.2 | [SSC-0.2](SSC-0.2.md) |
| Mundos físicos 2D na página (`world`, `body`, gravidade, colisão, arrastar e arremessar) | 0.3 | [SSC-0.3](SSC-0.3.md) |
| Molas nos canais 3D (`x/y/z`, `rotateX/Y/Z`, `scaleX/Y/Z`) | 0.4 | [SSC-0.4](SSC-0.4.md) |
| Mundos físicos 3D dentro de uma `scene` (`space: scene`, `fixed`, `floor`) | 0.5 | [SSC-0.5](SSC-0.5.md) |

## Canais

| Canal | Lê do FluxStyle | Escreve | Desde |
| --- | --- | --- | --- |
| 1, 2 | `target.offsetX`, `target.offsetY` | `presentation.offsetX/Y` (px) | 0.1 |
| 3 | `target.scale` | `presentation.scale` | 0.2 |
| 4 | `target.rotate` | `presentation.rotate` (graus) | 0.2 |
| 5 | `target.opacity` | `presentation.opacity` | 0.2 |
| 6–8 | `target.x/y/z` (FS 30..32) | posição na cena | 0.4 |
| 9–11 | `target.rotateX/Y/Z` (FS 33..35) | giro na cena | 0.4 |
| 12–14 | `target.scaleX/Y/Z` (FS 36..38) | escala na cena | 0.4 |

Um nó que é corpo de um mundo não pode ter mola nos canais de posição do mesmo espaço (`S301`).

## Mundos

| Campo | Mundo `page` (0.3) | Mundo `scene` (0.5) |
| --- | --- | --- |
| `space` | `page` (padrão) | `scene`, primeiro campo |
| `gravity` | `x, y` em px/s², ±10000px | `x, y, z` em unidades/s², ±1000; padrão `0, -9.8, 0` |
| `bounds` | `contain` | meias-larguras `x, y, z`, 0.1 a 30000; padrão `8, 8, 8` |
| `floor` | — | `-y <= floor < y`; padrão `-y` |
| `body`: `restitution`, `friction`, `draggable` | sim | sim |
| `body`: `fixed` | — | sim |

Passo fixo de 1/120 s, até 8 passos por quadro; o mundo dorme depois de 30 passos calmos e abre já assentado
(`settle`, até 1200 passos). Até 64 corpos por mundo. Colliders: esfera, caixa alinhada aos eixos e laje (plano fixo).

## Limites

64 KiB de fonte, 32 motions, 64 canais, 128 seletores ligados, quota agregada de 256 canais por página no host,
16 mundos 3D por página no AssisBrowser.

## Depois da 1.0

Colliders girados, corpos dentro de grupos de `model`, impulso pedido pelo script da página e juntas.
