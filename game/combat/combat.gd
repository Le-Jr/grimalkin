class_name Combat
extends RefCounted
## Consultas de combate no plano do chão (o jogo é top-down, a altura não importa).
## Gatos ficam no grupo "cats" e inimigos no grupo "enemies".

const CATS := &"cats"
const ENEMIES := &"enemies"


static func flat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0.0, v.z)


static func flat_dist(a: Vector3, b: Vector3) -> float:
	return flat(a - b).length()


## Inimigos vivos.
static func enemies(tree: SceneTree) -> Array[Enemy]:
	var out: Array[Enemy] = []
	for n in tree.get_nodes_in_group(ENEMIES):
		var e := n as Enemy
		if e and e.is_alive():
			out.append(e)
	return out


## Gatos de pé (não caídos).
static func cats_standing(tree: SceneTree) -> Array[Cat]:
	var out: Array[Cat] = []
	for n in tree.get_nodes_in_group(CATS):
		var c := n as Cat
		if c and not c.is_downed():
			out.append(c)
	return out


static func nearest(from: Vector3, nodes: Array, max_dist := INF) -> Node3D:
	var best: Node3D = null
	var best_d := max_dist
	for n in nodes:
		var d := flat_dist(from, n.global_position)
		if d < best_d:
			best_d = d
			best = n
	return best


## Alvos dentro de um setor (arco) à frente de `origin`. `half_angle` em graus.
static func in_arc(targets: Array, origin: Vector3, dir: Vector3, radius: float, half_angle: float, body_radius := 0.4) -> Array:
	var out := []
	var d := flat(dir).normalized()
	var cos_limit := cos(deg_to_rad(half_angle))
	for t in targets:
		var to := flat(t.global_position - origin)
		var dist := to.length()
		if dist > radius + body_radius:
			continue
		if dist < body_radius or d.dot(to / dist) >= cos_limit:
			out.append(t)
	return out


static func in_circle(targets: Array, center: Vector3, radius: float, body_radius := 0.4) -> Array:
	return targets.filter(func(t: Node3D) -> bool: return flat_dist(t.global_position, center) <= radius + body_radius)


## Alvos num retângulo de `length` x `width` saindo de `origin` na direção `dir`.
static func in_line(targets: Array, origin: Vector3, dir: Vector3, length: float, width: float, body_radius := 0.4) -> Array:
	var out := []
	var d := flat(dir).normalized()
	for t in targets:
		var to := flat(t.global_position - origin)
		var along := to.dot(d)
		if along < -body_radius or along > length + body_radius:
			continue
		if absf(to.cross(d).y) <= width * 0.5 + body_radius:
			out.append(t)
	return out


## Ajuda de mira: se houver inimigo perto da direção pedida, mira nele.
static func assist(tree: SceneTree, origin: Vector3, dir: Vector3, max_range: float, max_angle := 35.0) -> Vector3:
	var d := flat(dir).normalized()
	if d == Vector3.ZERO:
		return dir
	var best := d
	var best_score := -INF
	var cos_limit := cos(deg_to_rad(max_angle))
	for e in enemies(tree):
		var to := flat(e.global_position - origin)
		var dist := to.length()
		if dist < 0.01 or dist > max_range:
			continue
		var dot := d.dot(to / dist)
		if dot < cos_limit:
			continue
		var score := dot * 2.0 - dist / max_range
		if score > best_score:
			best_score = score
			best = to / dist
	return best


static func apply(targets: Array, hit: Hit) -> int:
	for t in targets:
		t.take_hit(hit)
	return targets.size()
