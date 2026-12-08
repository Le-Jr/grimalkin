# 07 · Técnico

> Decidido: **Godot 4.x** e arte 3D estilizada. O resto são recomendações para discutir.

## Engine

| Engine | Prós | Contras |
|---|---|---|
| **Godot 4** ✅ (decidido) | Gratuita e open source, sem royalties, ótima para 2D e 3D estilizado, GDScript rápido de iterar, multiplayer de alto nível embutido | Ferramentas de console exigem terceiros, ecossistema menor |
| Unity | Ecossistema enorme, Netcode for GameObjects, muitos assets | Histórico de mudanças de licença |
| Unreal | Visual top | Pesado para o escopo, overkill para top-down estilizado |

**Escolhida:** **Godot 4.x**. Arte **3D estilizada** (decidido; ver [06](06-direcao-de-arte.md)), câmera em perspectiva fixa com FOV baixo (ou ortográfica) a ~45° a 55°.

### Pontos técnicos do 3D
- Renderer **Forward+** (PC) com fallback **Mobile** para Steam Deck se necessário.
- Shader de toon/painterly próprio + shader de pelo (shells) com LOD: menos camadas quando a câmera se afasta.
- Orçamento inicial: herói ~15–25k tris, inimigo comum ~5–10k, até ~60 inimigos na tela.
- Pano: `SoftBody3D` ou bones de física/spring bones nas capas.
- Assets: Blender → glTF 2.0 → Godot.

## Arquitetura sugerida (alto nível)

```
/game
  /core          # loop, estado da run, seeds, save
  /characters    # base Cat + 4 classes (dados + habilidades)
  /abilities     # sistema de habilidades data-driven (Resource por habilidade)
  /ai            # Utility AI dos companheiros + IA de inimigos
  /enemies       # inimigos por mitologia
  /world
    /rooms       # salas feitas à mão (cenas)
    /generation  # gerador de grafo da run + decoração procedural
  /meta          # hub, melhorias, desbloqueios
  /ui
  /net           # sincronização co-op
/assets
/docs            # este diretório
```

### Princípios
- **Data-driven:** habilidades, bênçãos, inimigos e salas definidos como dados (Resources/JSON) para balancear sem mexer em código.
- **Mesma interface para jogador e IA:** o gato recebe "intenções" (mover, atacar, usar habilidade) de um **Controller**, que pode ser `PlayerController`, `AIController` ou `NetworkController`. Isso torna trivial a troca jogador ↔ IA no meio da run.
- **Localização desde o dia 1:** nenhum texto fixo no código. Tudo em tabelas de tradução (CSV/PO do Godot), com **EN** e **PT-BR** no início.
- **Seed única por run** controla geração de salas, drops e spawns (determinismo para online e debug).

## IA dos companheiros
- **Utility AI:** cada ação recebe uma pontuação por contexto (HP dos aliados, distância de ameaças, recargas). Executa a maior.
- Camada de **comandos do jogador** ajusta os pesos (Agressivo/Defensivo/Siga/Foque).
- Parâmetros de dificuldade (tempo de reação, chance de "Perfeito" do Samurai, precisão do Mago).

## Multiplayer
- **Fase 1:** co-op **local** (mais simples, valida o design).
- **Fase 2:** online **host-cliente** (um jogador é o host autoritativo). Até 4 jogadores. Steam networking ou relay.
- Projetar desde o início com o padrão Controller acima, para não reescrever na fase online.

## Plataformas-alvo (proposta)
PC (Steam) primeiro, depois Steam Deck e consoles.
