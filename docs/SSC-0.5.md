# SansSCript 0.5

Estado: implementado em [`std/sanscript.assis`](../std/sanscript.assis) e testado em
[`tests/test-sanscript-05.py`](../tests/test-sanscript-05.py). Etapa 4 do plano
"FluxStyle e SansSCript 1.0: 3D em tempo real": **mundos físicos dentro das cenas 3D** do HTDL 0.7.
Todo arquivo 0.1 a 0.4 continua válido e se move exatamente igual; `ssc 0.5;` implica tudo do 0.4.

```sscr
ssc 0.5;

world Mesa {
    space: scene;
    gravity: 0, -9.8, 0;
    bounds: 4, 4, 4;
    floor: -0.5;

    body .peca { restitution: 0.3; friction: 0.5; draggable: true; }
    body .tampo { fixed: true; }
}

bind #mesa to Mesa;
```

Exemplo em [`exemplos/0.5/mesa.sscr`](../exemplos/0.5/mesa.sscr).

## Gramática nova

| Campo | Onde | Valores | Padrão | Erros |
| --- | --- | --- | --- | --- |
| `space` | primeiro campo do `world` | `page` (mundo 2D do 0.3) ou `scene` | `page` | fora do início ou repetido `S201`; outro nome `S204` |
| `gravity` | mundo `scene` | três números sem unidade, unidades de cena/s², cada um em ±1000 | `0, -9.8, 0` | `px` `S204`; dois números `S101`; fora da faixa `S202` |
| `bounds` | mundo `scene` | meias-larguras `x, y, z`, números 0.1..30000 | `8, 8, 8` | `contain` `S204`; fora `S202` |
| `floor` | só mundo `scene` | número, `-y <= floor < y` | `-y` | em mundo de página ou repetido `S201`; fora `S202` |
| `fixed` | `body` de mundo `scene` | `true` ou `false` | `false` | em mundo de página `S201`; outro valor `S204` |

Sem `ssc 0.5;`, `space` e `fixed` são `S201`.

## Como o mundo 3D funciona

- **Espaço:** unidades da cena (Q16), mão direita, y para cima, como o FluxStyle 0.5. O mundo é a caixa
  `[-x, x] × [floor, y] × [-z, z]` em volta da origem da cena.
- **Corpos:** os `model` da cena que casam com um `body`. A forma do collider vem do `shape` do HTDL:
  `sphere` vira esfera (raio = maior meia-largura), `plane` vira uma laje fixa logo abaixo da superfície,
  o resto (`box`, `cylinder`, `cone`, modelos `.glb`) vira caixa alinhada aos eixos. A rotação do modelo não gira o
  collider. Até 64 corpos por mundo.
- **Passo fixo** de 1/120 s, até 8 passos por quadro, até 8 passadas de contato por passo; esfera-esfera,
  esfera-caixa (ponto mais próximo) e caixa-caixa (eixo de menor penetração). Massas iguais; corpos fixos, protegidos
  ou na mão têm massa infinita. Restituição (abaixo de 0.3 unidade/s não quica) e atrito de Coulomb.
- **Repouso:** depois de 30 passos calmos (< 0.04 unidade/s) o mundo dorme e para de custar CPU.
  `settle()` roda até 1200 passos de uma vez, para a página abrir com a cena já assentada.
- **Ponteiro:** `grab/drag/release` recebem um ponto da cena (por exemplo onde o raio do ponteiro encontra um plano
  de arrasto). Soltar mantém a velocidade do ponteiro (arremesso).
- **Movimento reduzido:** nada cai nem quica; arrastar leva o corpo direto ao ponteiro, empurrado para fora das paredes
  e dos outros corpos, que não se movem; soltar não arremessa.
- **Determinismo:** só inteiros; o mesmo arquivo e a mesma sequência de quadros dão o mesmo resultado bit a bit, com e
  sem otimização.

## API

- `Program.world_space(index)`: 2 (página), 3 (cena) ou 0 (não há mundo).
- `Program.world(index)` recusa mundos de cena (`S403`); `Program.space(index)` devolve um `Space` novo.
- `Program.add_scene_body(space, index, documento, nó, x, y, z, hx, hy, hz, shape)`: adiciona o nó se algum `body`
  casar com ele (0 adicionado, 1 nenhum `body` casou, ou o código de `Space.add`). `shape`: 1 caixa, 2 esfera, 3 plano.
- `Space`: `add`, `position(nó, eixo 1..3)`, `speed`, `settle`, `advance(ms, aba_visível, reduzido)`, `grab`, `drag`,
  `release`, `protect`, `asleep`, `moving`, `bodies`, `close`.

## Próximas etapas

O AssisBrowser ligar os mundos de cena (corpos a partir dos itens da cena, posições na composição) e, no 1.0, picking
pelo raio do ponteiro, AssisWeb e colliders girados.
