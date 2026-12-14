# SansSCript 0.3: mundos físicos

Estado: implementado em [`std/sanscript.assis`](../std/sanscript.assis) (`World` e as declarações `world`/`body`)
e testado em [`tests/test-sanscript-03.py`](../tests/test-sanscript-03.py). É o nível B do
[documento 07](especificacao/07-propostas-visuais-e-ssc.md): uma região da página vira uma pequena cena
física 2D. Tudo do [SSC 0.2](SSC-0.2.md) continua igual (`ssc 0.3;` também liga as extensões do 0.2).

```sscr
ssc 0.3;

world Workbench {
    gravity: 0px, 900px;
    bounds: contain;

    body .card { restitution: 0.25; friction: 0.5; draggable: true; }
    body .weight { restitution: 0.05; friction: 1; }
}

bind #workbench to Workbench;
```

## O que é um mundo

- `bind seletor to Mundo;` escolhe a **região**: o nó cuja caixa de layout delimita a cena. Dois mundos na mesma
  região são `S301`.
- `body seletores { ... }` escolhe quais descendentes da região são **corpos**. Cada corpo é a própria caixa de
  layout (retângulo), começa na posição do layout e se move só na apresentação: o SSC escreve
  `presentation.offsetX`/`offsetY` do corpo. Layout, árvore, ordem de leitura e foco não mudam.
- Os seletores são `#id` e `.classe`, com listas (`body .a, #b { }`), como no `bind` do 0.2.

| Campo | Onde | Valor | Padrão |
| --- | --- | --- | --- |
| `gravity: x, y;` | `world` | duas distâncias em px por segundo², de −10000px a 10000px | `0px, 0px` |
| `bounds: contain;` | `world` | os corpos ficam dentro da região (paredes nos quatro lados) | `contain` |
| `restitution` | `body` | 0 (não quica) a 1 (quica sem perder energia) | 0 |
| `friction` | `body` | 0 a 2, atrito de Coulomb nos contatos | 0.4 |
| `draggable` | `body` | `true`/`false`: o usuário pode agarrar e arremessar | `false` |

Campo desconhecido ou repetido é `S201`, valor fora da faixa `S202`, tipo errado `S204`. Nomes de `world`,
`motion` e `preset` não podem se repetir entre si (`S205`); `world` e `body` passam a ser reservadas.
Limites: 8 mundos por arquivo, 64 seletores de corpo, 64 corpos por mundo.

## Como a simulação funciona

- Passo fixo de 1/120 s e no máximo oito passos por amostra, como as molas; aba oculta pausa sem recuperar tempo.
- Estado inteiro (Q16.16), sem ponto flutuante: a mesma entrada dá o mesmo movimento em qualquer máquina.
  Velocidades são limitadas a 20000 px/s.
- Integração: a gravidade soma à velocidade e a velocidade move o corpo. Depois, até oito passadas de contato:
  pares de caixas que se sobrepõem são separados pelo eixo de menor penetração e trocam impulso
  (`restitution` = menor dos dois, `friction` = menor dos dois), e as paredes trazem os corpos de volta para a
  região. Choques mais lentos que 30 px/s não quicam, para pilhas assentarem.
- Repouso: quando nenhum corpo passa de 4 px/s por 30 passos seguidos, o mundo dorme e para de gastar passos até
  algo mudar (arrastar, um corpo novo, proteção).
- **Primeira apresentação:** o host chama `settle()` ao criar o mundo; a página já abre com a cena assentada,
  sem animação de queda (até 1200 passos de uma vez).

## Arrastar e arremessar

O navegador entrega o ponteiro em coordenadas da região: `grab(nó, x, y)`, `drag(x, y)` e `release()`.
Enquanto agarrado, o corpo segue o ponteiro e empurra os outros como se tivesse massa infinita; ao soltar, ele
mantém a velocidade do ponteiro (arremesso). Só corpos com `draggable: true` podem ser agarrados, um por vez.
Um clique continua sendo uma decisão discreta (contrato C9): arrastar não dispara ações da página.

## Acessibilidade e privacidade

- **Movimento reduzido:** nada anima. Gravidade e quiques param; arrastar move o corpo direto para o ponteiro e
  soltar não arremessa. A cena continua utilizável, porque mover os objetos é a própria função.
- **Foco e edição:** `protect(nó, true)` congela o corpo focado e o transforma em obstáculo imóvel até
  `protect(nó, false)`.
- A página não lê posições nem velocidades (contrato C11); só o compositor do navegador lê `offset()`.

## API AssisScript (para o navegador)

```assis
val index: int = program.region(document, region_node);          // -1 sem mundo, -2 conflito (S301)
own world: sanscript::World = program.world(index, width, height);   // tamanho da região, Q16 px
program.add_body(world, index, document, node, x, y, w, h);         // 0 corpo, 1 não é corpo deste mundo
world.settle();                                                     // abre já em repouso
world.advance(elapsed_ms, tab_visible, reduced_motion);
world.offset(node, 1); world.offset(node, 2);                       // presentation.offsetX / offsetY
world.grab(node, x, y); world.drag(x, y); world.release(); world.protect(node, on);
```

Um nó que é corpo não pode ter também uma mola em `offsetX`/`offsetY` (o host deve dar `S301`): o mundo é o
único produtor desses canais nele. Escala, rotação e opacidade continuam disponíveis por `motion`.

## O que fica para depois

Formas além de retângulo, massa diferente por corpo, juntas e ímãs, rotação física, eventos de colisão/repouso
para o AssisScript (adiados como no 0.1) e o nível C (layout por forças).
