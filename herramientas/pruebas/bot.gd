extends Node
## BOT DE PRUEBAS: juega solo para los recorridos automáticos (herramientas/pruebas/recorrido.gd).
## No se usa en el juego. Avanza los diálogos, contesta las preguntas y pelea los combates
## eligiendo el ataque que más daño hace (y curándose cuando está en rojo).
##
##   elecciones: respuestas para las preguntas (hud.elegir) en orden. Si se acaban, elige la primera.

var elecciones: Array = []
var compras: Array = []             # objetos que compra cuando se abre una tienda (luego la cierra)
var registro: Array[String] = []     # lo que fue pasando (para el informe)
var combates := 0
var registrar_mensajes := false     # guarda los mensajes del combate (para revisar mecánicas)
var mensajes: Array[String] = []
var acciones_combate := 0
var ultimo_resultado := ""        # "victoria", "derrota", "captura"... del último combate
var pausa_combate := false          # avanza los mensajes pero no elige acciones (para tomar fotos)
var _ocupado_combate := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _process(_delta: float) -> void:
	var escena := get_tree().current_scene
	if escena == null:
		return
	# Diálogos: adelantar todo
	for caja in get_tree().get_nodes_in_group("caja_dialogo"):
		if caja.has_method("esta_activa") and caja.esta_activa():
			if caja.get("_escribiendo"):
				caja.set("_escribiendo", false)
			else:
				caja.emit_signal("_avanzar")
	# Preguntas (hud.elegir)
	var hud = escena.get_node_or_null("HUD")
	if hud:
		var panel = hud.get_node_or_null("Eleccion")
		if panel and panel.visible:
			var botones: Array = []
			for b in panel.find_children("*", "Button", true, false):
				botones.append(b)
			panel.set_meta("cuadros", int(panel.get_meta("cuadros", 0)) + 1)
			if not botones.is_empty() and int(panel.get_meta("cuadros")) > 3:
				var i: int = int(elecciones.pop_front()) if not elecciones.is_empty() else 0
				i = clampi(i, 0, botones.size() - 1)
				registro.append("Elige: " + botones[i].text)
				panel.name = "EleccionRespondida"
				botones[i].pressed.emit()
	# Tiendas: compra lo pedido y cierra
	if hud:
		var tienda = hud.get_node_or_null("PanelTienda")
		if tienda and tienda.visible:
			tienda.set_meta("cuadros", int(tienda.get_meta("cuadros", 0)) + 1)
			if int(tienda.get_meta("cuadros")) > 3:
				tienda.set_meta("cuadros", 0)
				for id in compras:
					var antes := int(Juego.objetos.get(id, 0))
					tienda._comprar(id)
					registro.append("Compra %s: %s" % [id, "sí" if int(Juego.objetos.get(id, 0)) > antes else "no"])
				compras.clear()
				tienda.cerrar()
	if not Juego.resultado_combate.is_empty():
		ultimo_resultado = str(Juego.resultado_combate.get("resultado", ""))
	# Combate
	if escena.get_script() and str(escena.get_script().resource_path).ends_with("combate.gd") and not pausa_combate:
		_jugar_combate(escena)
	if registrar_mensajes and escena.get("mensaje") is Label:
		var txt: String = escena.mensaje.text
		if txt != "" and (mensajes.is_empty() or mensajes[-1] != txt):
			mensajes.append(txt)
	# Saltarse la espera de los mensajes del combate
	if escena.has_method("_esperar_lectura"):
		escena.set("_saltar_espera", true)


func _jugar_combate(c: Node) -> void:
	if c.terminado or _ocupado_combate:
		return
	var opciones: GridContainer = c.opciones
	if opciones.get_child_count() == 0:
		return
	var botones: Array = opciones.get_children().filter(func(b): return b is Button and not b.is_queued_for_deletion())
	if botones.is_empty():
		return
	var primero: String = botones[0].text
	acciones_combate += 1
	if acciones_combate > 4000:
		push_error("BOT: el combate no termina nunca")
		get_tree().quit(3)
		return
	if c.tipo == "tutorial_captura":
		for b in botones:
			if not b.disabled and b.text in ["Mochila", "Capturar"]:
				b.pressed.emit()
				return
		for b in botones:
			if not b.disabled and b.text.begins_with("Granada"):
				b.pressed.emit()
				return
		return
	if c.mensaje.text == "Elige otra carta:":
		# Como una persona: saca la carta que mejor le pega al rival que quedó en el campo
		var vivas := Juego.equipo().filter(func(x): return x["hp"] > 0)
		var elegido := 0
		var mejor_v := -1.0
		for i in mini(vivas.size(), botones.size()):
			var v: float = _fuerza(c, vivas[i], c.enemigo)
			if v > mejor_v:
				mejor_v = v
				elegido = i
		botones[elegido].pressed.emit()
		return
	if primero != "Luchar":
		return
	_ocupado_combate = true
	var accion := _decidir(c)
	_ocupado_combate = false
	if acciones_combate % 1 == 0:
		registro.append("%s %d/%d vs %s %d/%d -> %s" % [c.aliado["nombre"], c.aliado["hp"], c.aliado["hp_max"], c.enemigo["nombre"], c.enemigo["hp"], c.enemigo["hp_max"], accion.get("movimiento", {}).get("nombre", accion["tipo"])])
	c._turno(accion)


var _curo_ultimo := false
var _combate_visto := 0


func _decidir(c: Node) -> Dictionary:
	var a: Dictionary = c.aliado
	var e: Dictionary = c.enemigo
	# Curarse en rojo (solo curas que la Ley Marcial permite; con la Gárgola en el campo no sirve: el Candado)
	# (como una persona: no se cura dos turnos seguidos; si el rival pega más de lo que cura, mejor atacar)
	var curo_antes := _curo_ultimo
	_curo_ultimo = false
	if a["hp"] < a["hp_max"] * 0.3 and e.get("pasiva", "") != "candado" and not curo_antes:
		for id in ["cura_50", "cura_40", "cura_80", "racion"]:
			if Juego.tiene_objeto(id) and not (c.get("_ley_marcial") and float(Juego.OBJETOS[id]["valor"]) > 0.5):
				_curo_ultimo = true
				return { "tipo": "objeto", "id": id }
	if (a.get("infectado", false) or a.get("paralizado", 0) > 0 or a.get("confundido", 0) > 0) and Juego.tiene_objeto("antidoto") and randf() < 0.4:
		return { "tipo": "objeto", "id": "antidoto" }
	# Al empezar cada pelea, como una persona que leyó las pistas: si otra carta le pega mucho mejor
	# a la bestia que salió, cambia a esa (una sola vez por combate).
	if _combate_visto != c.get_instance_id():
		_combate_visto = c.get_instance_id()
		var eq := Juego.equipo()
		var actual: float = _mejor_golpe(c, a["movimientos"], e) * float(a["ataque"])
		var mejor_i := -1
		var mejor_c := actual * 1.5   # cambiar cuesta un turno: solo si vale mucho la pena
		for i in eq.size():
			if i == c.indice_aliado or eq[i]["hp"] <= 0 or eq[i]["hp"] < a["hp"] * 0.75:
				continue   # (una carta frágil que entra recibe el golpe gratis)
			var v: float = _fuerza(c, eq[i], e)
			if v > mejor_c:
				mejor_c = v
				mejor_i = i
		if mejor_i >= 0:
			return { "tipo": "cambio", "indice": mejor_i }
	var mejor = null
	var mejor_v := -1.0
	for mov in a["movimientos"]:
		var p := float(mov["poder"]) * int(mov.get("golpes", 1))
		if p <= 0:
			continue
		var v: float = p * c._modificador_tipo(mov["tipo"], e)
		if e.get("pasiva", "") == "reflejo" and mov["tipo"] in c.TIPOS_FISICOS:
			v *= 0.7
		if e.get("camuflado", 0) > 0 and (mov["tipo"] == "termico" or int(mov.get("golpes", 1)) > 1):
			v *= 3.0
		if e.get("pasiva", "") == "membrana" and mov["tipo"] in c.TIPOS_FISICOS:
			v *= 0.5   # el consejo del combate: la gelatina absorbe los golpes físicos
		if v > mejor_v:
			mejor_v = v
			mejor = mov
	if mejor == null or mejor_v <= 0.0:
		# Nada le hace daño: cambiar de carta si se puede
		var eq := Juego.equipo()
		for i in eq.size():
			if i != c.indice_aliado and eq[i]["hp"] > 0:
				return { "tipo": "cambio", "indice": i }
		mejor = a["movimientos"][0]
	return { "tipo": "ataque", "movimiento": mejor }


func _mejor_golpe(c: Node, movimientos: Array, e: Dictionary) -> float:
	var mejor := 0.0
	for mov in movimientos:
		var v: float = float(mov.get("poder", 0)) * int(mov.get("golpes", 1)) * c._modificador_tipo(mov["tipo"], e)
		if e.get("pasiva", "") == "membrana" and mov["tipo"] in c.TIPOS_FISICOS:
			v *= 0.5
		mejor = maxf(mejor, v)
	return mejor


## Cuánto daño le haría esa carta al rival (poder x tipo x su ataque a su nivel).
func _fuerza(c: Node, carta: Dictionary, e: Dictionary) -> float:
	var nivel := Juego.nivel_carta(carta)
	return _mejor_golpe(c, Juego.movimientos(carta["id"], nivel), e) * float(Juego.stats(carta["id"], nivel)["ataque"])
