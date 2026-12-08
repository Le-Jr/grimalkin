# 03 · Gameplay

## Pilares

1. **Combate rápido e legível** em câmera top-down 3/4 (gênero action-roguelike).
2. **Co-op de verdade:** as quatro classes se complementam e têm combos entre si.
3. **Nunca falta time:** jogando sozinho ou com menos de 4, a **IA controla os gatos restantes**.
4. **Cada morte conta a história** (sistema de Vidas).

## Loop principal

```
Refúgio (hub) ─► escolhe portal/bioma ─► salas procedurais ─► chefe ─► Semente
     ▲                                                                   │
     └────────── time caído (gasta Vidas) ou vitória: volta com recursos ◄─┘

9 Vidas do grupo acabaram ─► O Reinício TOTAL (volta ao Prólogo, perde todo o progresso)
```

- **Run:** sequência de ~10 a 15 salas por bioma + mini-chefe + chefe.
- **Dentro da run:** recompensas temporárias chamadas **Bênçãos**, dadas por espíritos míticos *não* corrompidos (Iara, Atena, Bastet, Odin...). Cada bênção modifica habilidades.
- **Fora da run (meta-progressão):** recursos permanentes (**Âmbar**, **Fios do Véu**) gastos no Refúgio para melhorar os gatos, desbloquear armas alternativas, NPCs e lore.

## Sistema de Vidas: **Nove Vidas** ✅ *(decidido em 2026-12-08)*

**Regra central:** o grupo tem **9 Vidas**. Quando elas acabam, **o jogo reinicia** (a campanha volta ao começo).

### Como uma Vida é gasta
- Um gato com HP zerado fica **caído** por alguns segundos. Um aliado pode revivê-lo (Potira revive 2x mais rápido). **Revivido = não gasta Vida.**
- Se ninguém reviver a tempo, ele **gasta 1 Vida** e Yby o puxa pelas raízes: ele **volta no início da próxima sala**. Ninguém fica de fora do co-op esperando.
- **Time inteiro caído ao mesmo tempo** = gasta 1 Vida **por gato caído** e a run termina: todos voltam ao Refúgio. As Sementes já conquistadas são mantidas.

### Contador
- As 9 Vidas são do **grupo** (um "fio" compartilhado que Yby trançou com as vidas dos quatro). No HUD aparecem como **9 marcas de pata** em volta do rosto de Yby.
- Recuperar Vidas é **raro**: +1 ao vencer cada **chefe de bioma** (máximo de 9) e, às vezes, em **Salas Segredo**.

### Quando as 9 acabam: **O Reinício Total** ✅ *(decidido em 2026-12-08)*
- Narrativa: sem vidas para sustentar os gatos, Yby é forçada a usar o **Renascimento incompleto**. O tempo volta para a **Noite do Céu Aberto** e tudo recomeça. Os gatos guardam só **fragmentos de memória**.
- **Perde tudo:** Sementes, atos, chefes vencidos, melhorias, Âmbar e desbloqueios. Volta ao Prólogo como num jogo novo.
- **Mantém apenas:** o contador de **Ciclo** (proposta) e o conhecimento do próprio jogador.
- Cada reinício aumenta o contador de **Ciclo**. Alguns diálogos e segredos só aparecem em ciclos posteriores ("eu já vi isso antes...").

### Possibilidade em aberto: **Ecos** (o que poderia sobreviver ao Reinício)
> Não está ativo no design padrão. Fica guardado como opção para avaliar em playtest, ou como **modo mais leve** (dificuldade/opção de acessibilidade), caso o reinício total se mostre punitivo demais.

- As melhorias compradas com Âmbar se dividiriam em **normais** (perdidas no Reinício) e **Ecos** (permanentes, mais caros e menores).
- Também poderiam sobreviver o lore da Biblioteca e os cosméticos.
- Assim o reinício dói, mas a próxima tentativa começa um pouco mais forte.

## Controles base (gamepad / teclado)

| Ação | Descrição |
|---|---|
| Ataque | Combo básico |
| Especial | Habilidade de classe com recarga |
| Habilidade 2 | Segunda habilidade (utilidade) |
| Esquiva | Dash com invulnerabilidade curta (i-frames) |
| Supremo | Barra que enche causando/recebendo dano |
| Interagir / Reviver | Segurar perto de aliado caído |

---

## Classes

Valores relativos de 1 a 5. Números finais serão ajustados no protótipo.

| | HP | Dano | Velocidade | Alcance | Dificuldade |
|---|---|---|---|---|---|
| Mago | 2 | 4 (área) | 3 | 5 | ★★★ |
| Curandeira | 3 | 1 | 3 | 3 | ★★ |
| Paladino | 5 | 4 (pesado) | 1 | 2 | ★ |
| Samurai | 2 | 3 (5 se preciso) | 5 | 2 | ★★★★ |

### Mago
**Lumi: magia arcana/estelar + poções (híbrido druida/alquimista).**
- **Ataque: Faísca Estelar.** Projéteis mágicos disparados pelo astrolábio. O terceiro tiro do combo se divide.
- **Especial: Poção Arremessada.** Joga um frasco que gera uma área. Tipos que se alternam ou são escolhidos via Bênçãos: **Ácida** (dano contínuo), **Gélida** (lentidão), **Fumaça** (inimigos perdem o alvo).
- **Habilidade 2: Mira da Luneta.** Marca um inimigo: ele recebe +dano de todo o time e fica visível através de paredes.
- **Supremo: Constelação.** Desenha uma constelação no chão. Estrelas caem sobre os inimigos dentro dela.
- **Passiva: Chapéu de Alumínio.** Imune a **Sussurro** (efeito de controle mental/confusão da entidade). Aliados próximos recebem resistência parcial.
- **Ampulheta (passiva secundária):** uma vez por sala, ao receber dano fatal, volta 2 segundos no tempo (posição e HP).

### Curandeira
**Potira: cura e proteção. Ataque físico fraquíssimo.**
- **Ataque: Tapinha de Pata.** Dano mínimo, mas aplica **Semente**: inimigos que morrem com Semente soltam uma pequena cura.
- **Especial: Chuva de Orvalho.** Área de cura contínua.
- **Habilidade 2: Abraço de Folha.** Escudo em um aliado (absorve dano e o próximo efeito negativo).
- **Supremo: Florescer.** Cura total em área, revive instantaneamente aliados caídos no raio e cria raízes que prendem inimigos.
- **Passiva: Olhos Fechados.** Imune a ataques de **olhar** (Medusa, basilisco, Ammit...) e enxerga inimigos invisíveis pela "aura da vida". Revive aliados 2x mais rápido.
- **Orbe Âmbar:** carrega Âmbar extra para o meta (presente de Yby).

### Paladino
**Yaguara: tanque berserker, dano pesado e lento, que fica mais perigoso quanto mais apanha.**
- **Ataque: Golpe de Espadão.** Combo lento de 3 golpes em arco largo. O último **atordoa**. Segurar o botão carrega o golpe.
- **Especial: Bote da Onça.** Corre em linha reta, empurra e derruba inimigos.
- **Habilidade 2: Rugido.** **Provoca** os inimigos próximos (eles miram nele) e ganha armadura temporária.
- **Supremo: Juízo do Felino.** Crava a espada no chão: onda de choque enorme. Aliados próximos ficam invulneráveis por um instante. Com a Fúria cheia, vira **Fera Desperta** (ver abaixo).
- **Passiva: Coroa de Espinhos.** Reflete parte do dano corpo a corpo e resiste a empurrões.
- **Mecânica: Fúria (berserker).**
  - Barra que enche ao **receber dano**, ao acertar golpes e, muito mais rápido, **quando um aliado cai**.
  - Quanto mais cheia, mais **dano e velocidade de ataque** ele ganha (até +50% / +30% no máximo), e golpes viram **roubo de vida** a partir de 50%.
  - **Fúria cheia → Fera Desperta** (ativação manual, ~8 s): fica maior, o pelo arrepia, os olhos brilham, os combos não podem ser interrompidos e cada golpe gera onda de choque. Em troca, **não pode ser curado nem receber escudo** enquanto dura.
  - A Fúria esvazia aos poucos fora de combate.
  - Equilíbrio: ele continua tanque (alto HP e armadura), mas o jogador é incentivado a ficar **na linha de frente apanhando**, e não a recuar.
- **Fraqueza:** dash curto e esquiva lenta. Tem que *tankar* em vez de desviar. Na Fera Desperta, fica vulnerável sem suporte.

### Samurai
**Kage: precisão, velocidade e recompensa por timing.**
- **Ataque: Corte Rápido.** Combo rápido de dano médio-baixo.
- **Especial: Iaijutsu (saque).** Segura para embainhar e solta para um corte em linha. Se soltar na **janela perfeita** (indicador visual/sonoro), o golpe causa **dano crítico massivo** e atravessa inimigos. Errar o timing = dano normal e recarga maior.
- **Habilidade 2: Contra-Golpe (parry).** Janela curta. Se acertar, anula o ataque e contra-ataca com crítico garantido.
- **Supremo: Mil Cortes.** Some e reaparece cortando todos os inimigos da tela (dano escala com quantos "Perfeitos" acertou na sala).
- **Passiva: Foco.** Cada acerto perfeito consecutivo aumenta o dano (acumula até 5). Tomar dano zera.
- **Fraqueza:** HP baixo e dano medíocre se o jogador não acerta o timing.

---

## Combos entre classes (sinergias)

| Combo | Efeito |
|---|---|
| Rugido (Paladino) + Poção Ácida (Mago) | Inimigos agrupados pela provocação recebem dano em área |
| Mira da Luneta (Mago) + Iaijutsu (Samurai) | Alvo marcado tem janela perfeita maior |
| Abraço de Folha (Curandeira) + Bote da Onça (Paladino) | Bote com escudo explode em espinhos de folha ao terminar |
| Aliado cai + Fúria (Paladino) | Yaguara enche a Fúria e ganha atração de inimigos, protegendo quem está revivendo |
| Poção Gélida (Mago) + Golpe carregado (Paladino) | Inimigo congelado se estilhaça (dano extra) |
| Florescer (Curandeira) + Mil Cortes (Samurai) | Inimigos presos pelas raízes recebem crítico garantido |
| **Supremo Conjunto** (todos com barra cheia) | "As Nove Vidas": ataque cinemático dos 4 juntos |

## Co-op e IA

### Modos
- **Solo:** controla 1 gato; os outros 3 são IA. Pode **trocar de gato** a qualquer momento, inclusive no meio do combate (troca instantânea, estilo tag) ✅. O gato que fica para trás passa para a IA. Proposta: recarga curta na troca (~1–2 s) para evitar abuso. Gato caído não pode ser escolhido.
- **Co-op local** (tela compartilhada, 2 a 4 jogadores) e **online** (2 a 4).
- Jogadores entram e saem no meio da run: a IA assume o gato.

### IA companheira (comportamento por classe)
- **Comandos simples** pelo D-pad: *Agressivo*, *Defensivo*, *Me siga*, *Foque meu alvo*.
- **Mago IA:** mantém distância, usa poção onde há grupos e marca o alvo mais forte.
- **Curandeira IA:** fica perto de quem tem menos HP, prioriza reviver e usa escudo antes de ataques fortes telegrafados.
- **Paladino IA:** fica entre o grupo e os inimigos, provoca quando um aliado frágil é cercado e ativa a Fera Desperta quando há muitos inimigos ou um aliado caído.
- **Samurai IA:** flanqueia, faz parry em ataques telegrafados. A IA acerta "Perfeitos" com probabilidade configurável pela dificuldade.
- A IA deve ser **útil, mas nunca melhor que um bom jogador**, e nunca roubar a cena (não termina chefes sozinha).
- Implementação sugerida: **Utility AI** (pontua ações) + árvore de comportamento simples (ver [07-tecnico.md](07-tecnico.md)).

### Escala de dificuldade por número de jogadores
Mais jogadores humanos = mais HP nos inimigos e mais inimigos por onda. A IA conta como ~0,7 de um jogador no cálculo.

## Inimigos e status (resumo)
- **Sussurro:** confusão/controle (inverte comandos ou faz atacar aliados). O Mago é imune.
- **Olhar:** petrificação/medo. A Curandeira é imune.
- **Corrupção:** reduz cura recebida.
- Mais em [04-inimigos.md](04-inimigos.md).
