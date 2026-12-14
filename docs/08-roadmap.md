# 08 · Roadmap

## Fase 0: Conceito *(atual)*
- [x] Key art e conceito dos 4 gatos
- [x] Documento de enredo, personagens, gameplay, inimigos, mundo
- [x] Estilo de arte: 3D estilizado + ilustrações 2D
- [x] Engine: Godot 4
- [x] Título de trabalho (*Grimalkin*) e nomes (Lumi, Potira, Yaguara, Kage)
- [ ] Verificar disponibilidade do título
- [x] Sistema de Vidas (9 Vidas, reinício ao acabar)
- [ ] Fechar decisões pendentes ([DECISOES.md](DECISOES.md)): equipe, idioma, troca de gato no solo
- [ ] Moodboard por bioma
- [ ] Concept art: turnaround (frente/lado/costas/top-down) de cada gato, fiel à key art
- [ ] Teste de estilo 3D: 1 gato (sugestão: Lumi, o Mago) modelado com shader painterly + pelo, validado na câmera top-down
  - [x] Lumi modelada em low-poly estilizado (Blender por script, ~21k tris) e no jogo *(2026-12-13)*
  - [x] Lumi antropomórfica (de pé), shader pintado, pelo em shells e contraluz *(2026-12-13)*
  - [x] Rig e animações idle, corrida e esquiva *(2026-12-13)*
  - [x] Potira, Yaguara e Kage no mesmo padrão (base comum `gato_base.py`) *(2026-12-13)*
  - [ ] Física de pano na capa, LOD do pelo, animações de ataque/especial/dano/vitória
- [ ] Teste de shader de pelo e física de capa no Godot

## Fase 1: Protótipo de combate (cinza)
**Objetivo:** "é divertido controlar os gatos?"
- [x] Projeto Godot criado, padrão Controller (Intent) e textos EN/PT-BR *(2026-12-13)*
- [x] Movimento, esquiva (com i-frames), câmera top-down *(2026-12-13)*
- [x] As 4 classes com ataque + especial (formas geométricas, sem arte) *(2026-12-13)*
  - [ ] Habilidade 2, supremo, golpe carregado da Yaguara, Fera Desperta
- [x] 3 tipos de Apagados: Andarilho, Corredor, Inchado, em ondas *(2026-12-13)*
- [x] Caído e reviver (Potira 2x), IA companheira que luta *(2026-12-13)*
  - [ ] Desvio de obstáculos (navegação) para IA e inimigos
- [x] 1 sala de arena *(2026-12-13)*
- [x] Co-op local 2 a 4 jogadores: entrar/sair com controle no meio da partida *(2026-12-13, falta testar com controles reais)*
- [x] Troca jogador ↔ IA (IA básica: segue o líder em formação) *(2026-12-13)*
- [x] Mira com mouse no teclado *(2026-12-13)*

## Fase 2: Vertical slice
**Objetivo:** 1 bioma jogável com cara de jogo final.
- [ ] Prólogo + Ato I (Metrópole Apagada) com arte final
- [ ] Gerador de salas + 10 a 15 salas feitas à mão
- [ ] Bênçãos (~15), mini-chefe e chefe Corpo-Seco Colossal
- [ ] Hub básico com Yby e melhorias
- [ ] Sistema de Vidas
- [ ] Trilha e SFX iniciais

## Fase 3: Produção
- [ ] Atos II a V e Ato Final
- [ ] Todos os inimigos e chefes
- [ ] Arcos pessoais e finais
- [ ] Co-op online
- [ ] Polimento da IA companheira

## Fase 4: Lançamento
- [ ] Demo pública (Steam Next Fest?)
- [ ] Early Access (opcional)
- [ ] 1.0
