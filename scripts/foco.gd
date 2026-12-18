@tool
extends Node2D
## Foco de búsqueda (Fortaleza de Hierro): un círculo de luz que recorre su ruta una y otra vez.
## Si alumbra a Pan, se ejecuta `evento` en scripts/historia.gd (la alarma).
## Se apaga para siempre cuando la bandera `apagar_si` está activa (ej. "fortaleza_liberada").

## Puntos que recorre (en coordenadas del mapa). Vuelve al primero al terminar.
@export var ruta: Array[Vector2] = []
@export var rapidez := 30.0
## Radio de la luz en píxeles (lo que "ve" el foco)
@export var radio := 24.0
@export var evento := "foco_fortaleza"
@export var apagar_si := ""

var _luz: Sprite2D
var _i := 0
var _pausa := 0.0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	add_to_group("focos")
	add_to_group("interactuables_flags")
	_luz = Sprite2D.new()
	var tex := GradientTexture2D.new()
	tex.width = 64
	tex.height = 64
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.9, 0.55, 0.32))
	g.set_color(1, Color(1.0, 0.9, 0.55, 0.0))
	g.add_point(0.75, Color(1.0, 0.9, 0.55, 0.24))
	g.add_point(0.9, Color(1.0, 0.88, 0.5, 0.1))
	g.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT   # bordes de pixel art
	tex.gradient = g
	_luz.texture = tex
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_luz.material = m
	_luz.z_index = 15
	add_child(_luz)
	actualizar()


## Ari le mostró a Pan el ángulo ciego: los focos se ven más chicos y lentos.
func _factor() -> float:
	return 0.7 if Juego.flag("ari_angulo_ciego") else 1.0


func apagado() -> bool:
	return apagar_si != "" and Juego.flag(apagar_si)


func actualizar() -> void:
	visible = not apagado()
	if _luz:
		_luz.scale = Vector2.ONE * (radio * _factor() * 2.0 / 64.0) * 1.15


func _process(delta: float) -> void:
	if Engine.is_editor_hint() or ruta.size() < 2 or apagado():
		return
	if _pausa > 0.0:
		_pausa -= delta
	else:
		var destino: Vector2 = ruta[(_i + 1) % ruta.size()]
		position = position.move_toward(destino, rapidez * _factor() * delta)
		if position.distance_to(destino) < 0.5:
			_i = (_i + 1) % ruta.size()
			_pausa = 0.6
	var mapa := get_tree().current_scene
	if mapa == null or not mapa.has_method("puede_guardar") or mapa.ocupado or mapa.hud.menu_abierto():
		return
	if Engine.has_meta("sin_focos"):   # los recorridos automáticos de prueba no esquivan focos
		return
	var pan: Node2D = mapa.pan
	if pan.global_position.distance_to(global_position) < radio * _factor() * 0.85:
		mapa.correr(Historia.ejecutar.bind(evento, self))


func _draw() -> void:
	if Engine.is_editor_hint():
		for i in ruta.size():
			draw_line(ruta[i] - position, ruta[(i + 1) % ruta.size()] - position, Color(1, 0.95, 0.5, 0.7), 1.0)
		draw_circle(Vector2.ZERO, radio, Color(1, 0.95, 0.5, 0.25))
