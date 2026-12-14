class_name Hud
extends CanvasLayer
## HUD provisório: cartão de cada gato (vida, especial, recurso da classe, quem controla),
## número da onda e avisos no centro da tela.

const CARD_W := 330.0

var party: Party
var waves: WaveDirector

var _cards: Array[Dictionary] = []
var _wave := Label.new()
var _banner := Label.new()
var _hint := Label.new()
var _banner_left := 0.0


func _ready() -> void:
	var box := VBoxContainer.new()
	box.position = Vector2(20, 16)
	box.add_theme_constant_override("separation", 10)
	add_child(box)
	for cat in party.cats:
		_cards.append(_make_card(box, cat))

	_wave.add_theme_font_size_override("font_size", 30)
	_wave.add_theme_constant_override("outline_size", 8)
	_wave.add_theme_color_override("font_outline_color", Color.BLACK)
	_wave.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_wave.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_wave.offset_top = 16
	_wave.grow_horizontal = Control.GROW_DIRECTION_BOTH
	add_child(_wave)

	_banner.add_theme_font_size_override("font_size", 64)
	_banner.add_theme_constant_override("outline_size", 14)
	_banner.add_theme_color_override("font_outline_color", Color.BLACK)
	_banner.set_anchors_preset(Control.PRESET_CENTER)
	_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_banner.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_banner.grow_vertical = Control.GROW_DIRECTION_BOTH
	_banner.offset_top = -220
	add_child(_banner)

	_hint.text = tr("HUD_HINT")
	_hint.add_theme_font_size_override("font_size", 20)
	_hint.add_theme_constant_override("outline_size", 6)
	_hint.add_theme_color_override("font_outline_color", Color.BLACK)
	_hint.anchor_top = 1.0
	_hint.anchor_bottom = 1.0
	_hint.offset_left = 24
	_hint.offset_top = -48
	add_child(_hint)

	party.roster_changed.connect(_refresh_owners)
	if waves:
		waves.wave_started.connect(func(n: int) -> void: show_banner(tr("HUD_WAVE") % n))
		waves.wave_cleared.connect(func(_n: int) -> void: show_banner(tr("HUD_WAVE_CLEARED")))
		waves.team_wiped.connect(func() -> void: show_banner(tr("HUD_TEAM_DOWN"), 2.5))
	_refresh_owners()


func show_banner(text: String, seconds := 1.6) -> void:
	_banner.text = text
	_banner_left = seconds


func _process(delta: float) -> void:
	_banner_left -= delta
	_banner.modulate.a = clampf(_banner_left / 0.4, 0.0, 1.0)
	if waves:
		_wave.text = (tr("HUD_WAVE") % waves.wave) + "  ·  " + (tr("HUD_ENEMIES") % (waves.alive.size())) if waves.wave > 0 else ""
	for card in _cards:
		_update_card(card)


func _make_card(parent: Control, cat: Cat) -> Dictionary:
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.06, 0.05, 0.07, 0.72)
	style.set_corner_radius_all(6)
	style.content_margin_left = 10
	style.content_margin_right = 10
	style.content_margin_top = 6
	style.content_margin_bottom = 8
	panel.add_theme_stylebox_override("panel", style)
	panel.custom_minimum_size.x = CARD_W
	parent.add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 3)
	panel.add_child(v)
	var title := Label.new()
	title.add_theme_font_size_override("font_size", 20)
	v.add_child(title)
	var hp := _bar(v, Color(0.45, 0.85, 0.4), 12)
	var row := HBoxContainer.new()
	v.add_child(row)
	var special := Label.new()
	special.add_theme_font_size_override("font_size", 16)
	special.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(special)
	var res_label := Label.new()
	res_label.add_theme_font_size_override("font_size", 16)
	row.add_child(res_label)
	var res := _bar(v, Color.WHITE, 6)
	return {"cat": cat, "title": title, "hp": hp, "special": special, "res_label": res_label, "res": res, "style": style}


func _bar(parent: Control, color: Color, height: float) -> ColorRect:
	var back := ColorRect.new()
	back.color = Color(0, 0, 0, 0.6)
	back.custom_minimum_size = Vector2(CARD_W - 20, height)
	parent.add_child(back)
	var fill := ColorRect.new()
	fill.color = color
	fill.size = Vector2(CARD_W - 20, height)
	back.add_child(fill)
	return fill


func _update_card(card: Dictionary) -> void:
	var cat: Cat = card.cat
	var hp: ColorRect = card.hp
	hp.size.x = (CARD_W - 20) * cat.hp_ratio()
	hp.color = Color(0.85, 0.3, 0.3) if cat.hp_ratio() < 0.3 else Color(0.45, 0.85, 0.4)
	var special: Label = card.special
	if cat.is_downed():
		special.text = "%s %d%%" % [tr("HUD_DOWNED"), roundi(cat.revive_progress * 100.0)]
		special.modulate = Color(1, 0.5, 0.5)
	elif cat.kit.special_left > 0.0:
		special.text = "%s: %.1fs" % [tr("HUD_SPECIAL"), cat.kit.special_left]
		special.modulate = Color(1, 1, 1, 0.5)
	else:
		special.text = "%s: %s" % [tr("HUD_SPECIAL"), tr("HUD_READY")]
		special.modulate = Color(1, 0.9, 0.5)
	var info := cat.kit.hud_resource()
	var res_label: Label = card.res_label
	var res: ColorRect = card.res
	res_label.text = info.get("text", "")
	res_label.modulate = info.get("color", Color.WHITE)
	res.get_parent().visible = info.has("ratio")
	if info.has("ratio"):
		res.size.x = (CARD_W - 20) * float(info.ratio)
		res.color = info.get("color", Color.WHITE)
	var style: StyleBoxFlat = card.style
	style.border_color = Color(1.0, 0.85, 0.45) if cat.is_human() else Color(0, 0, 0, 0)
	style.set_border_width_all(2 if cat.is_human() else 0)


func _refresh_owners() -> void:
	for card in _cards:
		var cat: Cat = card.cat
		var who := tr("CTRL_AI")
		if cat.controller is PlayerController:
			who = (cat.controller as PlayerController).label()
		(card.title as Label).text = "%s — %s · %s" % [cat.display_name(), tr(cat.data.role_key), who]
