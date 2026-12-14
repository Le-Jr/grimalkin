# Registro de Decisões

Registre aqui toda decisão de design (com data e motivo) e mova perguntas de "Em aberto" para "Decidido".

## Decidido

| Data | Decisão | Motivo |
|---|---|---|
| 2026-12-08 | Os 4 protagonistas são os gatos da key art, com **aparência canônica imutável** | Pedido do criador. A key art é a fonte da verdade |
| 2026-12-08 | Classes: Mago/Druida (magia + poções), Curandeira (cura, físico fraco), Paladino (tanque, dano pesado), Samurai (precisão/velocidade, frágil) | Pedido do criador |
| 2026-12-08 | Jogo **co-op até 4**, com **IA** preenchendo vagas | Pedido do criador |
| 2026-12-08 | Inimigos: Apagados (semi-zumbis) + criaturas míticas de várias culturas (brasileira, grega, egípcia etc.) | Pedido do criador |
| 2026-12-08 | **Estilo de arte: 3D estilizado com acabamento pintado** (shader painterly + pelo estilizado), câmera top-down fixa. Retratos, diálogos e cutscenes em **ilustração 2D** no estilo da key art | Animação reaproveitável em todas as direções, bestiário grande, iluminação de fogo/brilho igual à key art, zoom do co-op sem perda, skins fáceis |
| 2026-12-08 | **Engine: Godot 4.x** | Gratuita, open source, sem royalties, boa para 3D estilizado, multiplayer embutido |
| 2026-12-08 | **Título de trabalho: _Grimalkin_** (substitui _Arranhando o Vazio_). Mesmo nome em todos os idiomas | "Grimalkin" é um termo inglês antigo para gato velho, o gato das bruxas do folclore. Soa sombrio (*grim*) e é sobre gatos. ⚠️ É título de trabalho: falta verificar disponibilidade na Steam e no INPI/USPTO |
| 2026-12-08 | **Nomes: Lumi (Mago), Potira (Curandeira), Yaguara (Paladino), Kage (Samurai)** | Sons distintos (L, P, Y, K) para o co-op. Potira e Yaguara são tupi, como Yby |
| 2026-12-08 | **Paladino vira berserker:** mecânica de **Fúria** + estado **Fera Desperta** | Combina com o nome Yaguara (onça). Tanque que fica mais perigoso quanto mais apanha |
| 2026-12-08 | **Sistema de Vidas:** 9 Vidas, estilo roguelike. **Quando acabam, o jogo reinicia** (campanha volta ao Prólogo) | Pedido do criador. Dá peso real a cada morte |
| 2026-12-08 | **Reinício total** quando as 9 Vidas acabam: perde todo o progresso e volta ao Prólogo | Pedido do criador. Peso máximo para cada Vida |
| 2026-12-08 | **Solo: pode trocar de gato a qualquer momento**, inclusive em combate | Pedido do criador |
| 2026-12-08 | **Idiomas: inglês e PT-BR** desde o início (por enquanto) | Pedido do criador. Textos externalizados para facilitar novos idiomas depois |
| 2026-12-08 | Antagonista: entidade cósmica antiga e desconhecida. Missão dada pela protetora da Terra: reiniciar o planeta e destruir a entidade | Pedido do criador |
| 2026-12-13 | **Projeto iniciado em Godot 4.7.2 com GDScript**, `project.godot` na raiz do repositório e código em `game/` | Versão instalada na máquina. GDScript itera rápido e não exige .NET. Reversível enquanto o código for pequeno |
| 2026-12-13 | Código com identificadores em inglês e comentários em PT-BR. Textos do jogo em `game/i18n/textos.csv` | Segue a API do Godot e os nomes da arquitetura (doc 07). Localização desde o dia 1 |
| 2026-12-13 | **Modelos dos gatos gerados por script no Blender 5.3** (`art/blender/`) → glTF → Godot. Low-poly estilizado com acessórios em peças separadas; começa pela Lumi | Escolha do criador. Gratuito, reprodutível e versionável. Base para o protótipo, não arte final |
| 2026-12-13 | **Gatos antropomórficos:** andam de pé (bípedes), patas da frente como mãos, cabeça grande. Substitui "proporções de gato real" do doc 06 | Pedido do criador. Combina com a key art (os quatro estão de pé/eretos) e com o equipamento que carregam |
| 2026-12-13 | Acabamento do protótipo: shader **pintado** (faixas + pincelada + contraluz) e **pelo em camadas** (shells) no Godot; rig de 17 ossos e animações idle/walk/dash geradas por script no Blender | Primeira versão do "teste de estilo 3D" do roadmap |
| 2026-12-13 | **Os quatro gatos modelados** (protótipo): Potira, Yaguara e Kage seguem o mesmo pipeline da Lumi, com escala de altura relativa (Yaguara 1,18 > Kage 1,08 > Lumi 1,0 > Potira 0,97) | Yaguara "é o mais alto" (doc 02). Demais proporções escolhidas para a silhueta de cada um |
| 2026-12-13 | Gatos não colidem entre si (só com o mundo) | Co-op em tela compartilhada sem gatos se bloqueando. Revisar quando houver empurrões/knockback |

## Propostas (aguardando aprovação)

| Proposta | Onde está |
|---|---|
| Câmera top-down 3/4, action-roguelike | [06](06-direcao-de-arte.md) |
| Mapas: procedural híbrido (salas à mão + grafo procedural) | [05](05-mundo-e-mapas.md) |
| Vidas **compartilhadas pelo grupo** (9 no total, não 9 por gato) | [03](03-gameplay.md) |
| Gato não revivido volta na próxima sala (não sai do co-op) | [03](03-gameplay.md) |
| +1 Vida por chefe de bioma (máx. 9) e em Salas Segredo | [03](03-gameplay.md) |
| Reinício como loop temporal na história; manter só o contador de **Ciclo** para diálogos de "já vi isso" | [01](01-enredo.md), [03](03-gameplay.md) |
| Chapéu de alumínio / olhos fechados / coroa de espinhos / encarar o sussurro como motivo de cada um ter sobrevivido | [01](01-enredo.md) |
| Co-op local primeiro, online depois | [07](07-tecnico.md) |
| Modelo da Lumi em **escala 1,15** no jogo para ler melhor na câmera de cima (`model_scale` no `.tres`). A câmera talvez precise de mais zoom: os gatos ainda ficam pequenos | [06](06-direcao-de-arte.md) |
| Recarga de **1 s** na troca de gato no solo (já no protótipo, fácil de mudar em `Party.SWAP_COOLDOWN`) | [03](03-gameplay.md) |

## Em aberto

- [ ] **Verificar marca do título** (Steam, INPI, USPTO). Possível subtítulo: *Grimalkin: Nine Lives of Ash*. Reservas: *Nove Vidas de Cinza / Nine Lives of Ash*, *Arranhando o Vazio / Scratch the Void*, *Whiskerblight*.
- [ ] **Gênero dos gatos** (no doc, Potira está no feminino e os outros no masculino, de forma provisória).
- [ ] **Nome da entidade** (prov. "O Sussurro" / Ny'Khaal) e **da guardiã** (prov. Yby).
- [ ] **Ecos** (parte das melhorias sobrevive ao reinício): manter como possibilidade. Avaliar em playtest ou como modo mais leve.
- [ ] **Tamanho da equipe e orçamento**, que definem o escopo real.
- [ ] Ordem dos atos fixa ou escolhida pelo jogador?
- [ ] **Detalhes que o doc 02 não define e foram escolhidos no modelo** (confirmar ou corrigir):
  - Kage: **patas escuras** (o doc só fala de peito, focinho e queixo brancos), **katana no quadril esquerdo** com o cabo para a frente (lado tradicional; na key art ela aparece à direita da imagem) e **rabo baixo**, por baixo do manto.
  - Yaguara: cor do **frasco** (vidro vermelho-alaranjado com brilho fraco) e corrente pendurada na frente do cinto.
  - Potira: patas laranja-claras (não aparecem na key art).
- [ ] **Lado da luneta e da lanterna da Lumi:** `02-personagens.md` diz "luneta do lado esquerdo dele", mas na key art a luneta está do lado direito *dele* (esquerda de quem olha) e a lanterna do lado esquerdo. O modelo segue a key art; corrigir o texto ou o modelo.
