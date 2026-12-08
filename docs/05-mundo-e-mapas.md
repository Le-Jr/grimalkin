# 05 · Mundo e Mapas

## Recomendação: **procedural híbrido** (salas feitas à mão + montagem procedural)

Mapa 100% procedural (gerado tile a tile) costuma ficar genérico e difícil de balancear em combate. O padrão que funciona melhor em action-roguelikes:

1. **Salas desenhadas à mão** (arenas de combate, eventos, lojas, descanso), cada uma com várias **variações de spawn**.
2. Um **gerador de grafo** monta a sequência de salas da run (caminhos ramificados, escolha da próxima porta mostrando a recompensa).
3. **Decoração procedural** por cima: escombros, fogo, vegetação, variação de iluminação, para que salas repetidas pareçam diferentes.
4. **Seeds** reproduzíveis (bom para debug, co-op online e desafios diários).

### Estrutura de um bioma (por run)

```
[Entrada] → 3–5 salas de combate → [Evento/Loja] → 3–5 salas → [Mini-chefe]
          → 2–4 salas → [Descanso / Fonte de Yby] → [Chefe] → [Semente]
```

Tipos de sala:
| Tipo | Descrição |
|---|---|
| Combate | Ondas de inimigos. Recompensa visível na porta |
| Elite | Inimigos mais fortes, recompensa melhor |
| Bênção | Espírito mítico oferece 1 de 3 bênçãos |
| Mercador | Curupira mercador (Âmbar da run) |
| Evento | Escolhas narrativas, puzzles, libertar um Desperto |
| Descanso | Cura / Fonte de Yby |
| Desafio | Sala com regra especial (sem esquiva, contra o tempo...) |
| Segredo | Lore, cosméticos, Vidas extras |

## O Hub: **O Refúgio da Raiz** *(prov.)*

Uma grande cavidade dentro das raízes de Yby, embaixo das ruínas. Lá ficam:
- **O Rosto de Yby:** diálogos de história, entrega de Sementes.
- **Árvore de Melhorias:** gasta Âmbar em melhorias permanentes por gato.
- **Mercador** (Curupira liberto), **Biblioteca** (lore desbloqueado), **Área de treino** (testar combos).
- **Portais de Raiz** para cada bioma.
- O hub **muda visualmente** conforme as Sementes são recuperadas (fica mais verde, mais vivo).
- Momentos de gato: cochilar, caixa de papelão, novelo, derrubar coisas.

## Biomas

| # | Bioma | Visual | Mecânica de terreno | Inimigos principais |
|---|---|---|---|---|
| P | **Cidade em Chamas** | O cenário da key art: prédios em esqueleto, fogo, brasas | Prédios que desabam | Apagados |
| I | **Metrópole Apagada** | Megacidade brasileira em ruína (viadutos, ônibus, pichações), céu rasgado | Carros explosivos, buracos no asfalto | Apagados + Corpo-Seco |
| II | **Mata Corrompida** | Floresta tropical gigante com rachaduras de luz errada | Rios (Iara), vegetação que esconde inimigos, fogo se espalha | Folclore brasileiro |
| III | **Arquipélago Submerso** | Ruínas gregas meio afundadas, mar tempestuoso | Maré sobe e desce dividindo a arena | Grega |
| IV | **Deserto de Vidro** | Areia virou vidro com o céu aberto, pirâmides rachadas | Tempestade de areia (visão limitada), sol que queima | Egípcia |
| V | **Picos do Silêncio** | Montanhas, templos, neve, cerejeiras mortas | Neve que deixa lento, vento que empurra | Asiática |
| F | **O Rasgo** | Dentro da entidade: geometria impossível, memórias do mundo flutuando | Gravidade e orientação mudam | Servos da entidade |

## Progressão do mundo
- A ordem dos biomas II a V é **escolhida pelo jogador** (escalada de dificuldade pelo número de Sementes já obtidas).
- Depois de vencer um chefe, o bioma passa a ter **variações "renascidas"** em runs futuras (mais natureza, novos inimigos, segredos).
- **Modo pós-jogo:** "Ecos do Vazio", com modificadores de dificuldade empilháveis (tipo heat/pacto).
