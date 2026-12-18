extends RefCounted
## Guiones de los recorridos automáticos (ver herramientas/pruebas/recorrido.gd).

var r   # el recorrido (ayudantes: ir, tocar, evento, quieto, revisar)

const VALLE := "res://escenas/mapas/valle_ceniza.tscn"


func _init(recorrido) -> void:
	r = recorrido


## Valle Ceniza: pelea con Kael y la decisión (perdonar).
func valle() -> void:
	Juego.preparar_prueba(4)
	await r.quieto()
	var m = await r.ir(VALLE, "Sur")
	r.revisar(m != null and m.nombre_mapa == "valle_ceniza", "Llega a Valle Ceniza")
	r.revisar(Juego.flag("kael_en_monumento"), "Kael espera en el monumento")
	Juego.bonus_ataque = 3.0   # el bot pega fuerte: aquí se prueba la historia, no el equilibrio
	r.bot.elecciones = [0]
	await _pelear_hasta_ganar("Kael", VALLE, "Sur", "kael_derrotado")
	r.revisar(Juego.flag("kael_perdonado"), "Kael perdonado")
	r.revisar(Juego.tiene_objeto("codigos_capital"), "Tiene los Códigos de la Capital")


const CANON := "res://escenas/mapas/canon_helado.tscn"
const FORTALEZA := "res://escenas/mapas/fortaleza_hierro.tscn"


func _esperar(seg: float) -> void:
	var t := 0.0
	while t < seg:
		await r.get_tree().process_frame
		t += r.get_process_delta_time()


## El bot a veces pierde (juega peor que una persona): si pierde, duerme y lo intenta otra vez (hasta 3).
func _pelear_hasta_ganar(nodo: String, ruta: String, entrada: String, bandera: String) -> void:
	for intento in 3:
		var m = r.mapa()
		if m == null or m.scene_file_path != ruta:
			await r.ir(ruta, entrada)
		await r.tocar(nodo)
		if Juego.flag(bandera):
			return
		print("   (el bot perdió; reintenta)")
		Juego.dormir()


## Ciudad 5 completa: Cañón Helado, entrada a la fortaleza, misiones, focos, guardias, Valera y el ascensor.
func fortaleza() -> void:
	Juego.preparar_prueba(5)
	var m = await r.quieto()
	r.revisar(m != null and m.nombre_mapa == "canon_helado", "La prueba de la Ciudad 5 empieza en el Cañón Helado")
	r.revisar(Juego.flag("canon_visitado"), "Llegada al cañón")
	r.revisar("Fortaleza" in Juego.mision, "Misión: subir a la Fortaleza (%s)" % Juego.mision)
	Juego.bonus_ataque = 3.0   # aquí se prueba la historia; el equilibrio se prueba en valera_sin_ayuda
	await r.tocar("Mateo")
	r.revisar(Juego.flag("hablo_mateo"), "Habló con Mateo")
	await r.tocar("Emboscada")
	r.revisar(Juego.flag("bandido_derrotado"), "Venció al bandido de la emboscada")
	r.bot.elecciones = [0]
	await r.tocar("Bandida")
	r.revisar(Juego.flag("bandida_derrotada"), "Venció a la bandida del lago")
	m = await r.tocar("IrFortaleza")
	r.revisar(m != null and m.nombre_mapa == "fortaleza_hierro", "Entró a la Fortaleza escondido en el camión")
	r.revisar(Juego.flag("convoy_visto") and Juego.flag("fortaleza_visitada"), "Escena del convoy y llegada")
	r.revisar(Juego.lugar_descanso.get("mapa", "") == FORTALEZA, "Descanso en la enfermería")
	# Un foco alumbra a Pan: alarma y vuelve a la entrada del patio
	m = r.mapa()
	var foco: Node2D = m.get_node("Entidades/Foco1")
	m.pan.global_position = foco.global_position
	await _esperar(3.0)
	m = await r.quieto()
	r.revisar(int(Juego.flags.get("alarmas", 0)) >= 1, "Un foco dio la alarma")
	r.revisar(m.pan.global_position.distance_to(Vector2(29.5 * 16 + 8, 39 * 16 + 8)) < 40, "Pan volvió a la entrada del patio")
	Engine.set_meta("sin_focos", true)
	# El inhibidor de Ilse
	await r.tocar("Ilse")
	r.revisar(Juego.mision_activa("inhibidor_ilse"), "Misión de Ilse activa")
	await r.tocar("TrabajadorBobina")
	await r.tocar("Bobina2")
	await r.tocar("Bobina3")
	r.revisar(Juego.flag("bobina_Bobina1") and Juego.flag("bobina_Bobina2") and Juego.flag("bobina_Bobina3"), "Juntó las 3 bobinas")
	await r.tocar("Ilse")
	r.revisar(Juego.tiene_objeto("inhibidor") and Juego.mision_completa("inhibidor_ilse"), "Ilse armó el Inhibidor")
	# La ración de Ari (se compra la Piña en el contrabando de Remy)
	Juego.objetos.erase("racion")
	await r.tocar("Ari")
	r.revisar(Juego.mision_activa("racion_ari"), "Misión de Ari activa")
	r.bot.compras = ["racion"]
	await r.tocar("Remy")
	r.revisar(Juego.tiene_objeto("racion"), "Compró una Piña en lata a Remy")
	r.bot.elecciones = [0]
	await r.tocar("Ari")
	r.revisar(Juego.flag("ari_angulo_ciego") and Juego.mision_completa("racion_ari"), "Ari mostró el ángulo ciego")
	await r.tocar("Trabajador0")
	await r.tocar("Tomas")
	await r.tocar("InvMuro")
	await r.tocar("CamaFortaleza")
	# Guardias y Valera
	await r.tocar("PasoComandancia")
	r.revisar(Juego.flag("guardia_hierro_1_derrotado"), "Venció al primer guardia")
	await r.tocar("PasoComandancia")
	r.revisar(Juego.flag("guardia_hierro_2_derrotado"), "Venció al segundo guardia")
	r.revisar(Juego.flag("valera_espera"), "Valera espera en la comandancia")
	Juego.dormir()
	await _pelear_hasta_ganar("Valera", FORTALEZA, "Comandancia", "valera_derrotada")
	r.revisar(Juego.flag("valera_derrotada"), "Venció a Valera")
	r.revisar(Juego.flag("fortaleza_liberada"), "Fortaleza liberada")
	r.revisar(Juego.tiene_objeto("pase_valera"), "Tiene el Pase de Valera")
	await r.tocar("Trabajador1")
	await r.tocar("InvAscensor")
	# De vuelta por el desagüe y el cañón hasta el valle
	Engine.remove_meta("sin_focos")
	m = await r.tocar("SalidaSur")
	r.revisar(m != null and m.nombre_mapa == "canon_helado", "Sale por el desagüe al cañón")
	m = await r.tocar("SalidaSur")
	r.revisar(m != null and m.nombre_mapa == "valle_ceniza", "Baja del cañón al valle")
	m = await r.tocar("SalidaNorte")
	r.revisar(m != null and m.nombre_mapa == "canon_helado", "Del valle sube al cañón otra vez")
	m = await r.tocar("IrFortaleza")
	r.revisar(m != null and m.nombre_mapa == "fortaleza_hierro", "Vuelve a entrar a la fortaleza liberada")


## Si Pan ejecutó a Kael: la gente de la fortaleza le teme, pero la historia sigue igual.
func fortaleza_ejecutado() -> void:
	Juego.preparar_prueba(5)
	await r.quieto()
	Juego.flags.erase("kael_perdonado")
	Juego.flags["kael_ejecutado"] = true
	Juego.bonus_ataque = 3.0
	await r.tocar("Mateo")
	var m = await r.tocar("IrFortaleza")
	r.revisar(m != null and m.nombre_mapa == "fortaleza_hierro", "Entró a la fortaleza")
	Engine.set_meta("sin_focos", true)
	await r.tocar("Ilse")
	await r.tocar("Remy")
	for i in 4:
		await r.tocar("Trabajador%d" % i)
	await r.tocar("PasoComandancia")
	await r.tocar("PasoComandancia")
	await r.tocar("Valera")
	r.revisar(Juego.flag("fortaleza_liberada"), "Fortaleza liberada (Kael ejecutado)")
	Engine.remove_meta("sin_focos")


## Una partida guardada antes de la Ciudad 5 (misión "llegará en una próxima versión") sigue sin trabas.
func guardado_viejo_valle() -> void:
	Juego.preparar_prueba(5)
	await r.quieto()
	Juego.mision = "Valle Ceniza quedó atrás. Próximo destino: la Fortaleza de Hierro (llegará en una próxima versión)."
	for f in ["canon_visitado", "fortaleza_visitada", "convoy_visto"]:
		Juego.flags.erase(f)
	var m = await r.ir(VALLE, "Plaza")
	r.revisar(not ("próxima versión" in Juego.mision), "La misión vieja se actualiza (%s)" % Juego.mision)
	m = await r.tocar("SalidaNorte")
	r.revisar(m != null and m.nombre_mapa == "canon_helado", "La salida norte del valle lleva al Cañón Helado")
	r.revisar(Juego.flag("canon_visitado"), "Escena de llegada al cañón")
	# Guardar y cargar en el cañón
	r.revisar(Juego.guardar(), "Guarda en el cañón")


## Equilibrio: Valera contra el equipo de prueba de la Ciudad 5, SIN ataque extra. Pelea varias veces
## y muestra cuántas gana el bot (que juega peor que una persona). También revisa que salgan las mecánicas.
func valera_sin_ayuda() -> void:
	var ganadas := 0
	var vistas := {}
	var claves := {
		"ley marcial": "LEY MARCIAL", "destino": "DESTINO LETAL", "desmantelar": "desarman las placas",
		"golpe cargado": "se funde con la nieve", "francotirador": "francotirador", "inhibidor": "Inhibidor de Ilse",
	}
	var veces := 6
	for n in veces:
		Juego.preparar_prueba(5)
		await r.quieto()
		Juego.dar_objeto("inhibidor", 1)
		for f in ["fortaleza_visitada", "convoy_visto", "guardia_hierro_1_derrotado", "guardia_hierro_2_derrotado", "valera_espera"]:
			Juego.flags[f] = true
		await r.ir(FORTALEZA, "Comandancia")
		Engine.set_meta("sin_focos", true)
		r.bot.registrar_mensajes = true
		r.bot.mensajes.clear()
		await r.tocar("Valera")
		if Juego.flag("valera_derrotada"):
			ganadas += 1
		for k in claves:
			for msj in r.bot.mensajes:
				if claves[k].to_lower() in msj.to_lower():
					vistas[k] = true
					break
		print("   pelea %d: %s (%d mensajes)" % [n + 1, "GANA" if Juego.flag("valera_derrotada") else "pierde", r.bot.mensajes.size()])
	print("   Valera sin ayuda: el bot gana %d de %d" % [ganadas, veces])
	print("   mecánicas vistas: ", vistas.keys())
	for msj in r.bot.mensajes:
		print("     | ", msj)
	r.revisar(vistas.has("ley marcial"), "Se anuncia la Ley Marcial")
	r.revisar(vistas.has("destino"), "El Oráculo usa Destino Letal")
	Engine.remove_meta("sin_focos")


## Fotos de los mapas nuevos (correr SIN --headless, por ejemplo con xvfb-run). Se guardan en user://fotos/.
func fotos() -> void:
	Engine.time_scale = 1.0
	Juego.preparar_prueba(5)
	await r.quieto()
	DirAccess.make_dir_recursive_absolute(OS.get_user_data_dir() + "/fotos")
	var lugares := [
		[CANON, "Sur", Vector2(21.5, 50)], [CANON, "Sur", Vector2(21.5, 30)], [CANON, "Norte", Vector2(21.5, 8)],
		[FORTALEZA, "Patio", Vector2(29.5, 34)], [FORTALEZA, "Patio", Vector2(29.5, 22)], [FORTALEZA, "Comandancia", Vector2(29.5, 12)],
		[FORTALEZA, "Enfermeria", Vector2(47.5, 34)], [FORTALEZA, "Ascensor", Vector2(51, 12)], [FORTALEZA, "Sur", Vector2(10, 8)],
		[FORTALEZA, "Sur", Vector2(8, 26)],
	]
	Engine.set_meta("sin_focos", true)
	var n := 0
	for l in lugares:
		var m = r.mapa()
		if m == null or m.scene_file_path != l[0]:
			m = await r.ir(l[0], l[1])
		m.pan.global_position = Vector2(l[2].x * 16 + 8, l[2].y * 16 + 8)
		m.pan.get_node("Camara").reset_smoothing()
		await _esperar(1.2)
		n += 1
		var img: Image = r.get_viewport().get_texture().get_image()
		img.save_png(OS.get_user_data_dir() + "/fotos/%02d_%s.png" % [n, m.nombre_mapa])
		print("   foto ", n, " ", m.nombre_mapa)
	Engine.remove_meta("sin_focos")


## Toca todo lo que se puede tocar en el cañón y la fortaleza, antes y después de liberarla.
func fortaleza_todo() -> void:
	Juego.preparar_prueba(5)
	await r.quieto()
	Engine.set_meta("sin_focos", true)
	for liberada in [false, true]:
		if liberada:
			for f in ["guardia_hierro_1_derrotado", "guardia_hierro_2_derrotado", "valera_derrotada", "fortaleza_liberada"]:
				Juego.flags[f] = true
		await _tocar_todo(CANON, "Sur", ["Bandido", "Bandida", "IrFortaleza"])
		await _tocar_todo(FORTALEZA, "Patio", ["Valera", "Remy"])
	Engine.remove_meta("sin_focos")


## Toca uno por uno los nodos con evento de un mapa (los nombres se leen antes: un combate cambia de escena).
func _tocar_todo(ruta: String, entrada: String, saltar: Array) -> void:
	var m = await r.ir(ruta, entrada)
	var nombres: Array = []
	for n in m.get_node("Entidades").get_children():
		if n.get("evento") is String and n.get("evento") != "" and not n.name in saltar:
			nombres.append(n.name)
	for nombre in nombres:
		m = r.mapa()
		if m == null or m.scene_file_path != ruta:
			await r.ir(ruta, entrada)
		await r.tocar(nombre)


## Caminando de verdad (con las teclas) por el sendero del cañón: el bandido embosca a Pan.
func emboscada_caminando() -> void:
	Juego.preparar_prueba(5)
	var m = await r.quieto()
	Juego.bonus_ataque = 3.0
	m.pan.global_position = Vector2(28.5 * 16 + 8, 38 * 16 + 8)
	Input.action_press("mover_arriba")
	var t := 0.0
	while t < 20.0 and r.bot.combates == 0:
		await r.get_tree().process_frame
		t += r.get_process_delta_time()
		var e = r.get_tree().current_scene
		if e != null and e.get_script() and str(e.get_script().resource_path).ends_with("combate.gd"):
			break
	Input.action_release("mover_arriba")
	await r.quieto()
	r.revisar(Juego.flag("bandido_derrotado"), "El bandido embosca a Pan en el sendero (y pierde)")


## Caminando con los focos encendidos: cuántas veces lo ven antes de pasar (sin esperar el momento justo).
func focos_caminando() -> void:
	Juego.preparar_prueba(5)
	var m = await r.quieto()
	m.pan.global_position = Vector2(21.5 * 16 + 8, 16 * 16 + 8)
	await _caminar_hasta(Vector2.UP, func(): return r.mapa() != null and r.mapa().nombre_mapa == "fortaleza_hierro", 90.0)
	r.revisar(r.mapa() != null and r.mapa().nombre_mapa == "fortaleza_hierro", "Pasa el foco del portón y entra")
	m = await r.quieto()
	var antes := int(Juego.flags.get("alarmas", 0))
	await _caminar_hasta(Vector2.UP, func(): return Juego.flag("guardia_hierro_1_derrotado") or r.bot.combates > 0, 120.0)
	print("   alarmas en el patio: ", int(Juego.flags.get("alarmas", 0)) - antes)
	r.revisar(r.bot.combates > 0 or Juego.flag("guardia_hierro_1_derrotado"), "Cruza el patio hasta la comandancia")


func _caminar_hasta(dir: Vector2, listo: Callable, limite: float) -> void:
	var accion := "mover_arriba" if dir == Vector2.UP else "mover_abajo"
	var t := 0.0
	while t < limite and not listo.call():
		var m = r.mapa()
		if m != null and not m.ocupado and not Juego.cambiando_escena:
			Input.action_press(accion)
		else:
			Input.action_release(accion)
		await r.get_tree().process_frame
		t += r.get_process_delta_time()
		var e = r.get_tree().current_scene
		if e != null and e.get_script() and str(e.get_script().resource_path).ends_with("combate.gd"):
			r.bot.combates += 1
			break
	Input.action_release(accion)


## Foto del menú de prueba (correr SIN --headless).
func foto_menu() -> void:
	Engine.time_scale = 1.0
	r.get_tree().change_scene_to_file("res://escenas/menu.tscn")
	await _esperar(2.0)
	var menu = r.get_tree().current_scene
	menu._abrir_prueba()
	await _esperar(0.5)
	DirAccess.make_dir_recursive_absolute(OS.get_user_data_dir() + "/fotos")
	r.get_viewport().get_texture().get_image().save_png(OS.get_user_data_dir() + "/fotos/menu_prueba.png")
