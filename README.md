# Grimalkin *(título de trabalho)*

> Quatro gatos sobreviveram ao fim do mundo. Agora vão ter que salvá-lo.

Roguelike de ação **3D estilizado em top-down (câmera isométrica 3/4)** com **co-op para até 4 jogadores**. Os lugares sem jogador são preenchidos por **companheiros controlados por IA**. Uma entidade cósmica antiga, que ninguém conhecia, apagou a humanidade. A guardiã da Terra escolhe os quatro gatos que restaram para **reiniciar o planeta** antes que ele seja devorado de vez, e para destruir a entidade.

![Key art](docs/referencias/key-art-os-quatro-gatos.png)

## Documentação

| Arquivo | Conteúdo |
|---|---|
| [docs/01-enredo.md](docs/01-enredo.md) | Lore, a entidade, a guardiã, estrutura em atos, finais |
| [docs/02-personagens.md](docs/02-personagens.md) | **Aparência canônica** dos 4 gatos (a partir da key art), personalidade e papel |
| [docs/03-gameplay.md](docs/03-gameplay.md) | Loop roguelike, combate, habilidades de cada classe, co-op e IA |
| [docs/04-inimigos.md](docs/04-inimigos.md) | Bestiário: os Apagados e as criaturas míticas (brasileiras, gregas, egípcias etc.) |
| [docs/05-mundo-e-mapas.md](docs/05-mundo-e-mapas.md) | Biomas, geração procedural, hub |
| [docs/06-direcao-de-arte.md](docs/06-direcao-de-arte.md) | Estilo visual, câmera, paleta, áudio |
| [docs/07-tecnico.md](docs/07-tecnico.md) | Engine sugerida, arquitetura, rede |
| [docs/08-roadmap.md](docs/08-roadmap.md) | Fases de produção e marcos |
| [docs/DECISOES.md](docs/DECISOES.md) | Registro de decisões tomadas e perguntas em aberto |

## Os quatro gatos

**Lumi** (Mago/Druida) · **Potira** (Curandeira) · **Yaguara** (Paladino berserker) · **Kage** (Samurai)

## Fonte da verdade visual

`docs/referencias/key-art-os-quatro-gatos.png` é a **referência canônica** da aparência dos personagens. Qualquer arte, modelo ou sprite deve manter o que aparece nela. Os detalhes estão descritos em [docs/02-personagens.md](docs/02-personagens.md).

## Status

**Fase 1: protótipo cinza (iniciado em 2026-12-13).** Veja [docs/08-roadmap.md](docs/08-roadmap.md).

## Como rodar

Requer **Godot 4.7** (Forward+).

- **Editor:** abra o `project.godot` no Godot e aperte F5.
- **Testes:** `godot --headless --path . --script res://tests/smoke_test.gd` (grupo, troca, co-op, textos) e `godot --headless --path . --script res://tests/combat_test.gd` (habilidades, Apagados, reviver, ondas, IA). Num clone novo, rode antes `godot --headless --path . --import`.

**Comandos do protótipo:**
- **Teclado + mouse:** WASD move, o mouse mira, J ou clique esquerdo ataca (segure para o combo), K ou clique direito usa o especial (com o Kage, segure e solte na hora certa), F (segurar) revive, Espaço esquiva, Q/E troca de gato.
- **Controle:** Start entra no jogo, Back sai, analógico esquerdo move, direito mira, X ataca, Y especial (segurar com o Kage), A (segurar) revive, B esquiva, LB/RB troca de gato.

A arena manda ondas de Apagados que crescem; se o time inteiro cair, recomeça da onda 1.

## Código

```
project.godot
game/
  main.tscn / main.gd   # cena inicial do protótipo
  core/                 # Intent, controllers base e de jogador, Party (grupo), câmera
  characters/           # Cat (CharacterBody3D) + CatData; data/ com as 4 classes (.tres)
  characters/kits/      # habilidades de cada classe (ClassKit + .tres de balanceamento)
  combat/               # Hit, consultas de área, projéteis, áreas no chão, efeitos geométricos
  enemies/              # Enemy (base) + Andarilho, Corredor, Inchado; data/ com os .tres
  ai/                   # AIController (IA companheira)
  world/                # salas (arena cinza) e WaveDirector (ondas)
  ui/                   # HUD e barras de vida
  i18n/textos.csv       # todos os textos, EN e PT-BR
tests/                  # testes headless
assets/characters/      # modelos .glb importados pelo Godot (gerados, não edite à mão)
assets/import/          # scripts de pós-importação do Godot
art/blender/            # scripts do Blender que geram os modelos (fonte da verdade do 3D)
art/renders/            # renders de conferência dos modelos
```

**Modelos 3D:** requer **Blender 5.3**. Um script por gato (`lumi.py`, `potira.py`, `yaguara.py`, `kage.py`). Para regenerar a Lumi: `blender -b --python-exit-code 1 -P art/blender/lumi.py -- --render` (exporta `assets/characters/lumi/lumi.glb` com esqueleto e animações e renderiza vistas em `art/renders/`). O corpo, o esqueleto e as animações comuns ficam em `art/blender/gato_base.py` (sobre `lib_gatos.py`); shaders pintados em `game/shaders/`. Depois de gerar um `.glb` novo, aponte o script de importação dele para `res://assets/import/cat_model_import.gd`.
