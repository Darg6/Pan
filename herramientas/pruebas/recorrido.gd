extends Node
## RECORRIDOS AUTOMÁTICOS: juegan partes de la historia solos y revisan que todo funcione
## (sin errores, sin pantallas negras, banderas y misiones correctas). No se usan en el juego.
##
## Uso (desde la carpeta del proyecto):
##   godot --headless --path . res://herramientas/pruebas/recorrido.tscn -- <recorrido>
## Recorridos: valle, fortaleza, fortaleza_ejecutado, guardado_viejo_valle, ... (ver _ready)
## Si todo sale bien termina con "RECORRIDO OK" (código 0). Si algo falla, con "FALLA:" (código 1).

const Bot := preload("res://herramientas/pruebas/bot.gd")

var bot: Node
var fallas: Array[String] = []
var recorrido := ""


func _ready() -> void:
	if get_parent() != get_tree().root or get_tree().current_scene == self:
		# Sale de la escena actual para no desaparecer cuando el juego cambia de mapa
		get_tree().current_scene = null
	_empezar.call_deferred()


func _empezar() -> void:
	var args := OS.get_cmdline_user_args()
	recorrido = args[0] if not args.is_empty() else "fortaleza"
	Engine.time_scale = 6.0
	bot = Bot.new()
	bot.name = "BotPruebas"
	get_tree().root.add_child.call_deferred(bot)
	await get_tree().process_frame
	await get_tree().process_frame
	var guion = load("res://herramientas/pruebas/guiones.gd").new(self)
	if not guion.has_method(recorrido):
		_fin("No existe el recorrido: " + recorrido)
		return
	print("== Recorrido: ", recorrido)
	await guion.call(recorrido)
	_fin()


func _fin(error := "") -> void:
	if error != "":
		fallas.append(error)
	for l in bot.registro:
		print("   · ", l)
	if fallas.is_empty():
		print("RECORRIDO OK: ", recorrido, " (", bot.combates, " combates)")
		get_tree().quit(0)
	else:
		for f in fallas:
			print("FALLA: ", f)
		get_tree().quit(1)


# ---------------------------------------------------------------------------
# Ayudantes para los guiones
# ---------------------------------------------------------------------------

func revisar(condicion: bool, texto: String) -> void:
	if not condicion:
		fallas.append(texto)
		print("   ✗ ", texto)
	else:
		print("   ✓ ", texto)


func mapa() -> Node:
	var e := get_tree().current_scene
	if e != null and e.has_method("puede_guardar"):
		return e
	return null


## Espera a que haya un mapa quieto (sin eventos, sin combates, sin cambios de escena).
func quieto(limite := 240.0) -> Node:
	var t := 0.0
	var estable := 0
	var combate_visto := false
	while t < limite:
		await get_tree().process_frame
		t += get_process_delta_time()
		var e := get_tree().current_scene
		if e != null and e.get_script() and str(e.get_script().resource_path).ends_with("combate.gd") and not combate_visto:
			combate_visto = true
			bot.combates += 1
			var d: Dictionary = Juego.encuentro
			print("   ⚔ combate: ", d.get("entrenador", {}).get("nombre", d.get("tipo", "")), " ", d.get("equipo", []).map(func(x): return "%s %d" % [x["id"], x["nivel"]]))
		var m := mapa()
		if m != null and not m.ocupado and not Juego.cambiando_escena and m.is_node_ready():
			if combate_visto:
				print("   ⚔ volvió a ", m.nombre_mapa)
			combate_visto = false
			estable += 1
			if estable > 8:
				# nunca debe quedar la pantalla en negro
				if m.hud.transicion.color.a > 0.5:
					fallas.append("Pantalla negra en %s" % m.nombre_mapa)
					print("   ✗ pantalla negra en ", m.nombre_mapa)
					m.hud.transicion.color.a = 0.0
				return m
		else:
			estable = 0
	fallas.append("Se quedó trabado (más de %d s) en %s" % [limite, str(get_tree().current_scene.name if get_tree().current_scene else "nada")])
	print("   ✗ trabado")
	var mm := mapa()
	if mm:
		print("     ocupado=", mm.ocupado, " cambiando=", Juego.cambiando_escena, " flags kael:", Juego.flags.keys().filter(func(k): return "kael" in k))
		for n in mm.hud.get_children():
			print("     hud: ", n.name, " visible=", n.get("visible"))
		for caja in get_tree().get_nodes_in_group("caja_dialogo"):
			print("     caja activa=", caja.esta_activa(), " texto=", caja.texto.text)
	return mapa()


func ir(ruta: String, entrada: String) -> Node:
	Juego.ir_a_mapa(ruta, entrada)
	await get_tree().process_frame
	return await quieto()


## Toca algo del mapa (interactuable o disparador) por su nombre de nodo y espera a que termine todo.
func tocar(nombre: String) -> Node:
	var m := mapa()
	if m == null:
		fallas.append("No hay mapa para tocar " + nombre)
		return null
	var nodo: Node = m.get_node_or_null("Entidades/" + nombre)
	if nodo == null:
		nodo = m.get_node_or_null("Disparadores/" + nombre)
	if nodo == null:
		fallas.append("No existe el nodo %s en %s" % [nombre, m.nombre_mapa])
		print("   ✗ no existe ", nombre)
		return m
	print("   → ", nombre, " (", nodo.get("evento"), ")")
	if nodo is Node2D:
		m.pan.global_position = nodo.global_position + Vector2(0, 14)
	m.correr(Historia.ejecutar.bind(nodo.get("evento"), nodo))
	await get_tree().process_frame
	return await quieto()


func evento(nombre_evento: String) -> Node:
	var m := mapa()
	print("   → evento ", nombre_evento)
	m.correr(Historia.ejecutar.bind(nombre_evento, null))
	await get_tree().process_frame
	return await quieto()
