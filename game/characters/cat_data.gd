class_name CatData
extends Resource
## Dados de uma classe de gato (data-driven, ver docs/07-tecnico.md).
## Valores do protótipo cinza: ajustar em playtest.

@export var id: StringName
@export var name_key: String ## Chave de tradução do nome, ex.: CAT_LUMI
@export var role_key: String ## Chave de tradução da classe, ex.: ROLE_MAGE

@export_group("Vida e movimento")
@export_range(1.0, 1000.0) var max_hp: float = 100.0
@export var move_speed: float = 6.0
@export var acceleration: float = 45.0

@export_group("Esquiva")
@export var dash_speed: float = 18.0
@export var dash_duration: float = 0.18
@export var dash_cooldown: float = 0.6
@export var iframe_duration: float = 0.25

@export_group("Combate")
## Habilidades da classe (ataque + especial) com os valores de balanceamento.
@export var kit: ClassKit
## Multiplicador da velocidade para reviver aliados (Potira: 2x, docs/03-gameplay.md)
@export var revive_speed: float = 1.0

@export_group("Visual")
## Modelo 3D (glTF exportado de art/blender/). Sem modelo, o gato aparece como cápsula cinza.
@export var model: PackedScene
## Escala do modelo no jogo. Cabeça e ícones podem ser exagerados para ler na câmera de cima.
@export var model_scale: float = 1.0
## Pelo em camadas (FurShells): comprimento em metros e número de camadas. 0 camadas = sem pelo extra.
@export var fur_length: float = 0.02
@export_range(0, 16) var fur_shells: int = 8

@export_group("Protótipo")
## Cor da cápsula no protótipo cinza. Não é arte: a aparência canônica está em docs/02-personagens.md.
@export var proto_color: Color = Color.GRAY
