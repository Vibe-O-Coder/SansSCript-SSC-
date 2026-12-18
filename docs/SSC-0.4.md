# SansSCript 0.4

Estado: implementado em [`std/sanscript.assis`](../std/sanscript.assis) e testado em
[`tests/test-sanscript-04.py`](../tests/test-sanscript-04.py). Primeira etapa do plano
"FluxStyle e SansSCript 1.0: 3D em tempo real". Precisa do
[FluxStyle 0.5](https://github.com/Vibe-O-Coder/FluxStyle-FS-/blob/main/docs/FS-0.5.md), que define os destinos 3D,
e anima objetos das cenas do HTDL 0.7 (`scene`, `model`, `camera`, `light`).
Todo arquivo 0.1 a 0.3 continua válido e se move exatamente igual; `ssc 0.4;` implica tudo do 0.3 (mundos).

```sscr
ssc 0.4;

motion Giro {
    spring(target: fs.target.rotateY, preset: bouncy) -> presentation.rotateY;
    spring(target: fs.target.scaleX, preset: snappy) -> presentation.scaleX;
    spring(target: fs.target.y, frequency: 3Hz, dampingRatio: 0.6) -> presentation.y;
}

bind #cubo to Giro;
```

FS correspondente em [`exemplos/0.4/cubo.fxs`](../exemplos/0.4/cubo.fxs).

## Canais novos

| Canal | Propriedade do FS 0.5 | Id FS | Repouso (posição, velocidade em Q16) |
| --- | --- | --- | --- |
| 6 `x`, 7 `y`, 8 `z` | `target.x/y/z` | 30..32 | 1024, 32768 (como `offsetX`) |
| 9 `rotateX`, 10 `rotateY`, 11 `rotateZ` | `target.rotateX/Y/Z` | 33..35 | 1024, 32768 (como `rotate`) |
| 12 `scaleX`, 13 `scaleY`, 14 `scaleZ` | `target.scaleX/Y/Z` | 36..38 | 16, 512 (como `scale`) |

- Os nomes valem dos dois lados: `fs.target.rotateY` e `presentation.rotateY`. Sem `ssc 0.4;` são `S203`.
- Cada canal é uma mola independente com o mesmo gerador `ssc-gen-q28-v2` do 0.2, os mesmos presets e as mesmas regras
  de movimento reduzido, aba escondida e nó protegido. Um nó pode ter até 14 canais.
- Rotação é uma mola por eixo, em graus, na ordem de aplicação do FS (Z, depois Y, depois X). Mola em quaternion fica
  para depois da 1.0.
- Posições de cena seguem destinos até ±30000 unidades (os canais 2D continuam até ±4096 px); além disso o canal pula
  para o destino com `S401`.

## API

`Motion.at(axis)` e `Motion.speed(axis)` aceitam 1..14 (`sanscript::AXES`); `style_property(axis)` devolve 30..38 para
os canais novos. `Motion.axes()` é uma máscara de até 14 bits.

## Próximas etapas

O navegador desenhar a cena (etapa 2) e, no SSC 0.5, mundos 3D com gravidade em três eixos, esferas e caixas.
