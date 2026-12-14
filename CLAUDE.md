# CLAUDE.md

Projeto de jogo: action-roguelike top-down co-op (até 4, com IA) com quatro gatos no apocalipse. Fase atual: **protótipo cinza (Fase 1)** em **Godot 4.7 + GDScript**.

## Código
- Rodar testes: `godot --headless --path . --script res://tests/smoke_test.gd` e `res://tests/combat_test.gd` (o executável aqui é `Godot_v4.7.2-stable_win64_console.exe`).
- Identificadores de código em inglês; comentários e docs em PT-BR.
- Nenhum texto visível fixo no código: use chaves em `game/i18n/textos.csv` (EN + PT-BR) e `tr()`.
- Gatos só executam `Intent`; quem decide é o controller (`PlayerController`, `AIController`, depois rede). Não leia input dentro do `Cat`.
- Valores de balanceamento ficam nos `.tres` (`game/characters/data/`, `game/characters/kits/`, `game/enemies/data/`), não no código.
- Habilidades de classe ficam no `ClassKit` da classe; golpes passam por `Hit` e `take_hit()`. Todo ataque de inimigo tem aviso no chão antes.
- Modelos 3D são gerados por script em `art/blender/*.py` (Blender 5.3 em `C:/Program Files/Blender Foundation/Blender 5.3/blender.exe`). Edite o script, não o `.glb`. Depois de regenerar, confira os renders de `art/renders/` contra a key art e rode `--import` no Godot.
- Os gatos são **antropomórficos** (de pé, bípedes). Cada gato tem um script (`art/blender/<gato>.py`) que só descreve proporções, cores e acessórios; corpo, olhos, orelhas, esqueleto, capa e animações vêm de `gato_base.py` (sobre `lib_gatos.py`).
- Materiais: `pelo` usa o shader de pelo; nomes começando com `pano_` usam o shader de tecido; o resto fica PBR.
- Os `.glb` de gato usam `assets/import/cat_model_import.gd` como script de importação: troca os materiais `pelo` e `capa`/`couro`/`barbante` pelos shaders de `game/shaders/` e põe idle/walk/dash em loop. O pelo em camadas (`FurShells`) é criado em tempo de execução.

## Antes de qualquer trabalho
1. Leia `README.md` e `docs/DECISOES.md` (o que está decidido, o que está proposto e o que está em aberto).
2. Para arte, prompts de imagem ou descrição visual: siga **exatamente** `docs/02-personagens.md` e a imagem `docs/referencias/key-art-os-quatro-gatos.png`. A aparência dos gatos é canônica; não altere pelagem, olhos nem acessórios.

## Convenções
- Documentação em **português (PT-BR)**.
- Nomes provisórios são marcados com *(prov.)*. Não trate como definitivos.
- Toda nova decisão de design deve ir para `docs/DECISOES.md` com data.
- Não copie personagens, arte ou nomes de jogos existentes. Jogos citados são apenas referência de gênero.
