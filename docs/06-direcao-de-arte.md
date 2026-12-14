# 06 · Direção de Arte e Áudio

## Câmera: top-down 3/4 (isométrica inclinada). **Sim, faz sentido.**

Um action-roguelike top-down com câmera inclinada é o formato mais adequado para:
- **Co-op de 4:** todos visíveis na mesma tela, leitura clara de posição.
- **Combate legível:** telegrafia de ataques no chão.
- **Escopo viável** para equipe pequena (cenários modulares, sem câmera livre).

Câmera fixa (~45° a 55° de inclinação) com zoom dinâmico para enquadrar todos os jogadores no co-op local.

> Referência de **gênero**, não de visual: o jogo precisa ter identidade própria. A key art define essa identidade.

## Identidade visual: "fim do mundo épico, com gatos de verdade"

A key art define o tom:
- **Gatos com pelagem fofa**, **antropomórficos** (de pé, sobre duas patas, como na key art), vestindo **equipamento improvisado e esfarrapado**. *(Decidido em 2026-12-13.)*
- **Cenário:** ruína épica, fogo, fumaça, brasas, **luz dourada de pôr do sol**.
- **Contraste:** o fofo dos gatos contra a escala do apocalipse.

### Estilo: **3D estilizado com acabamento pintado** ✅ *(decidido em 2026-12-08)*

**No jogo (3D):**
- Modelos **mid-poly** com texturas **pintadas à mão** e **shader painterly** (sombreamento suave em faixas, bordas com leve pincelada, sem visual "plástico").
- **Pelo estilizado:** shells/cards de pelo ou mechas modeladas + shader de rim light, para reproduzir o contraluz dourado da key art. Volume e silhueta fofa importam mais que fio a fio.
- **Antropomórficos** ✅ *(2026-12-13)*: andam **de pé (bípedes)**, usam as patas da frente como mãos, cabeça **grande** (cara de filhote no caso da Lumi) para leitura top-down. Continuam com cara, pelo, rabo e "gatisse" de gato de verdade: não viram humanos com orelha de gato.
- **Implementação atual** (protótipo): `game/shaders/painterly*.gdshader` (sombra em faixas com tom arroxeado, pincelada por ruído, contraluz dourado) e pelo em camadas (`FurShells`, 8 shells) só nas partes de pelo; metais e vidro continuam PBR.
- Acessórios como **peças separadas** (chapéu de alumínio, capa, coroa, katana...), o que facilita skins e física de pano.
- **Física de pano/rig secundário** nas capas esfarrapadas (Mago, Paladino, e principalmente o manto do Samurai) e nas folhas da Curandeira.
- **Iluminação em tempo real** para o fogo, as brasas, o brilho azul da ampulheta, o âmbar do orbe e a cor da corrupção. Pós-processamento: bloom, névoa volumétrica leve, partículas de brasa.
- Cenários **modulares** (kits por bioma) para montar as salas e a decoração procedural.

**Fora do jogo (2D):**
- **Ilustrações pintadas no estilo da key art** para retratos de diálogo, telas de bênção, cartas de lore, cutscenes estáticas, tela de título e arte de loja.
- A key art (2D) é também a **referência para modelar os gatos em 3D**. A arte 2D existente orienta o 3D; ela não é substituída por ele.

**Pipeline sugerido:** Blender (modelagem, rig, animação) → exportação glTF → Godot 4. Texturas pintadas no Substance Painter/Blender ou ArmorPaint (gratuito).

**Prioridade de fidelidade:** os elementos **[ÍCONE]** de [02-personagens.md](02-personagens.md) precisam ser legíveis na câmera de cima. Na dúvida, exagerar o tamanho e o brilho deles.

## Paleta

| Uso | Cores |
|---|---|
| Mundo em ruína | Cinza-carvão, marrom queimado, laranja de fogo, dourado do pôr do sol |
| Heróis | Cada gato com a sua cor de leitura (roxo/prata, verde/âmbar, marrom/creme, preto/branco) |
| Yby / vida / cura | **Âmbar quente** e verde-folha |
| **A Entidade / corrupção** | Cor "impossível": **magenta-ciano iridescente** com tremulação/aberração cromática. Nunca usada em outra coisa |

Regra: **quanto mais perto da entidade, mais o mundo perde a saturação**, e só a cor da corrupção e os heróis continuam vivos.

## Animação e "gatisse"
- Idle com comportamento de gato: lamber a pata, espreguiçar, abanar o rabo, se assustar.
- Vitória de sala: cada gato tem uma reação (o Paladino senta em cima do inimigo derrotado, o Mago ajeita o chapéu, a Curandeira boceja, o Samurai embainha a katana devagar).
- Reações a dano exageradas e legíveis (pelo arrepiado).

## UI
- Molduras de **raízes e âmbar** (Yby) misturadas com **objetos improvisados** (papelão, fita adesiva, alumínio).
- Retratos dos gatos no HUD baseados na key art.
- Fonte de título: algo entre o épico e o artesanal.

## Áudio
- **Trilha:** orquestra épica misturada com **percussão e instrumentos brasileiros** (berimbau, alfaia, flauta indígena) e elementos de cada cultura por bioma (aulos grego, ney egípcio, shakuhachi japonês). A entidade tem um tema de **drones dissonantes e coral distorcido**.
- **SFX:** miados e rosnados reais como base das vozes dos gatos (sem diálogo falado; texto + vocalizações). O Sussurro é um **som binaural sussurrado** que "entra" no fone.
