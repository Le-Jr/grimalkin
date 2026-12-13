class_name Hud
extends CanvasLayer
## HUD provisório: quem controla cada gato e os comandos.

var party: Party

var _roster := Label.new()
var _hint := Label.new()


func _ready() -> void:
	_roster.position = Vector2(24, 20)
	_roster.add_theme_font_size_override("font_size", 26)
	add_child(_roster)
	_hint.text = tr("HUD_HINT")
	_hint.add_theme_font_size_override("font_size", 20)
	_hint.anchor_top = 1.0
	_hint.anchor_bottom = 1.0
	_hint.offset_left = 24
	_hint.offset_top = -48
	add_child(_hint)
	party.roster_changed.connect(_refresh)
	_refresh()


func _refresh() -> void:
	var lines := PackedStringArray()
	for cat in party.cats:
		var who := tr("CTRL_AI")
		if cat.controller is PlayerController:
			who = (cat.controller as PlayerController).label()
		lines.append("%s — %s · %s" % [cat.display_name(), tr(cat.data.role_key), who])
	_roster.text = "\n".join(lines)
