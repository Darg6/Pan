extends Control
## EL FINAL DEL JUEGO (después de vencer a Marcus). Lo abre scripts/historia_cuspide.gd.
##   Final A, "El Nuevo Amanecer": si perdonaste a Kael (diálogo "final_a" en datos/dialogos.json).
##   Final B, "El Trono de Ceniza": si ejecutaste a Kael (diálogo "final_b").
## Cada frase con "imagen" cambia la ilustración (arte/cinematica/<imagen>.png; "negro" = pantalla negra).
## Después: el mensaje en pantalla, los créditos y el post-juego (Pan vuelve a Cúspide y sigue jugando).

const CUSPIDE := "res://escenas/mapas/cuspide.tscn"

const MENSAJE_A := "La venganza terminó.\nLa humanidad comienza de nuevo."
const MENSAJE_B := "La venganza terminó.\nEl ciclo continúa."
const CREDITOS := [
	["PAN", "titulo"],
	["Las Seis Ciudades", ""],
	["", ""],
	["Idea, historia y personajes", "cabeza"],
	["Darg6", ""],
	["", ""],
	["Diseño del juego", "cabeza"],
	["Darg6", ""],
	["", ""],
	["Programación, pixel art y música", "cabeza"],
	["Darg6 y Claude", ""],
	["", ""],
	["Hecho con", "cabeza"],
	["Godot Engine", ""],
	["Letra Pixelify Sans", ""],
	["", ""],
	["Para Darg y Eve,", "cabeza"],
	["que soñaron un mundo con agua limpia para todos.", ""],
	["", ""],
	["", ""],
	["Gracias por jugar.", "titulo_chico"],
]

@onready var imagen: TextureRect = $Imagen
@onready var dialogo: PanelContainer = $CajaDialogo
@onready var boton_saltar: Button = $Saltar
@onready var transicion: ColorRect = $Transicion

var final_b := false
var _terminando := false
var _tween_imagen: Tween


func _ready() -> void:
	Juego.cambiando_escena = false
	final_b = Juego.flag("final_b")
	_preparar_postjuego()
	Sonido.ambiente("")
	Sonido.musica("final_b" if final_b else "final_a")
	boton_saltar.pressed.connect(_ir_al_postjuego)
	dialogo.linea_iniciada.connect(_al_iniciar_linea)
	imagen.modulate = Color.BLACK
	transicion.color = Color(1, 1, 1, 1)   # viene del golpe final, que se fundió a blanco
	var t := create_tween()
	t.tween_property(transicion, "color", Color(0, 0, 0, 0), 1.5)
	await t.finished
	await dialogo.mostrar("final_b" if final_b else "final_a")
	if _terminando:
		return
	await _mensaje_final()
	if _terminando:
		return
	await _creditos()
	_ir_al_postjuego()


## Deja la partida lista para el post-juego desde el principio: si se cierra el juego en medio
## de los créditos, al cargar Pan aparece en la fuente de Cúspide.
func _preparar_postjuego() -> void:
	Juego.flags["marcus_derrotado"] = true
	Juego.flags["marcus_rodillas"] = false
	Juego.flags["juego_terminado"] = true
	Juego.flags["aguja_abierta"] = true
	Juego.lugar_descanso = { "mapa": CUSPIDE, "entrada": "Fuente" }
	Juego.mision = "Post-juego: completa tu colección de criaturas."
	Juego.dormir()
	Juego.guardar_en_descanso()


func _al_iniciar_linea(linea: Dictionary) -> void:
	var nombre: String = linea.get("imagen", "")
	if nombre == "":
		return
	var tex: Texture2D = null
	if nombre != "negro":
		tex = Juego.textura("res://arte/cinematica/%s.png" % nombre)
		if tex == null:
			push_warning("No existe la imagen del final: " + nombre)
			return
	if _tween_imagen:
		_tween_imagen.kill()
	_tween_imagen = create_tween()
	if imagen.texture != null:
		_tween_imagen.tween_property(imagen, "modulate", Color.BLACK, 0.4)
	_tween_imagen.tween_callback(_poner_imagen.bind(tex))
	_tween_imagen.tween_property(imagen, "modulate", Color.WHITE, 0.8)
	_tween_imagen.parallel().tween_property(imagen, "scale", Vector2.ONE, 10.0)   # acercamiento lento


func _poner_imagen(tex: Texture2D) -> void:
	imagen.texture = tex
	imagen.pivot_offset = imagen.size / 2.0
	imagen.scale = Vector2(1.05, 1.05)


## "La venganza terminó..." en letras grandes. En el final B, antes, el golpe de una reja que se cierra.
func _mensaje_final() -> void:
	if final_b:
		Sonido.musica("")
		imagen.modulate = Color.BLACK   # corte seco a negro
		Sonido.efecto("reja", 1.0, 2.0)
		await get_tree().create_timer(2.2).timeout
	else:
		var t := create_tween()
		t.tween_property(imagen, "modulate", Color(0.35, 0.35, 0.4), 1.5)
		await t.finished
	var mensaje := Label.new()
	mensaje.name = "Mensaje"
	mensaje.text = MENSAJE_B if final_b else MENSAJE_A
	mensaje.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mensaje.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	mensaje.set_anchors_preset(Control.PRESET_FULL_RECT)
	mensaje.add_theme_font_size_override("font_size", 16)
	mensaje.add_theme_color_override("font_color", Color(0.75, 0.8, 0.95) if final_b else Color(1.0, 0.95, 0.8))
	mensaje.add_theme_color_override("font_outline_color", Color.BLACK)
	mensaje.add_theme_constant_override("outline_size", 4)
	mensaje.modulate.a = 0.0
	add_child(mensaje)
	move_child(mensaje, transicion.get_index())
	var t := create_tween()
	t.tween_property(mensaje, "modulate:a", 1.0, 2.0)
	t.tween_interval(4.0)
	t.tween_property(mensaje, "modulate:a", 0.0, 1.5)
	t.parallel().tween_property(imagen, "modulate", Color.BLACK, 1.5)
	await t.finished
	mensaje.queue_free()


## Los créditos suben despacio. Se pueden saltar con el botón.
func _creditos() -> void:
	if final_b:
		Sonido.musica("final_a")   # después del golpe de la reja, la música vuelve más suave
	var caja := VBoxContainer.new()
	caja.name = "Creditos"
	caja.add_theme_constant_override("separation", 2)
	caja.custom_minimum_size = Vector2(get_viewport_rect().size.x, 0)
	for par in CREDITOS:
		var l := Label.new()
		l.text = par[0]
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(get_viewport_rect().size.x - 40, 0)
		match par[1]:
			"titulo":
				l.theme_type_variation = &"TituloGrande"
			"titulo_chico":
				l.add_theme_font_size_override("font_size", 16)
			"cabeza":
				l.add_theme_color_override("font_color", Color(1.0, 0.82, 0.45))
		caja.add_child(l)
	add_child(caja)
	move_child(caja, transicion.get_index())
	var alto := get_viewport_rect().size.y
	caja.position = Vector2(0, alto)
	await get_tree().process_frame
	var destino := alto * 0.55 - caja.size.y   # termina con "Gracias por jugar" en el centro
	var t := create_tween()
	t.tween_property(caja, "position:y", destino, 22.0)
	t.tween_interval(3.0)
	await t.finished


func _ir_al_postjuego() -> void:
	if _terminando:
		return
	_terminando = true
	boton_saltar.disabled = true
	var t := create_tween()
	t.tween_property(transicion, "color", Color(0, 0, 0, 1), 0.8)
	await t.finished
	Juego.ir_a_mapa(CUSPIDE, "Fuente")
