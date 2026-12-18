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
	m = await r.tocar("InvAscensor")
	r.revisar(m != null and m.nombre_mapa == "cuspide", "El ascensor de carga sube a Cúspide")
	r.bot.elecciones = [0]
	m = await r.tocar("Ascensor")
	r.revisar(m != null and m.nombre_mapa == "fortaleza_hierro", "Y baja otra vez a la Fortaleza")
	# De vuelta por el desagüe y el cañón hasta el valle
	Engine.remove_meta("sin_focos")
	m = await r.ir(FORTALEZA, "Patio")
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


const CUSPIDE := "res://escenas/mapas/cuspide.tscn"
const AGUJA := "res://escenas/mapas/aguja_del_alba.tscn"


## Ciudad 6 completa (Kael perdonado): ascensor, Cúspide, Olmo, guardias, Marcus, el final A y el post-juego.
func cuspide() -> void:
	Juego.preparar_prueba(6)
	var m = await r.quieto()
	r.revisar(m != null and m.nombre_mapa == "fortaleza_hierro", "La prueba de la Ciudad 6 empieza en la Fortaleza")
	m = await r.tocar("InvAscensor")
	r.revisar(m != null and m.nombre_mapa == "cuspide", "El ascensor sube a Cúspide")
	r.revisar(Juego.flag("cuspide_visitada"), "Escena de llegada a Cúspide")
	r.revisar("Aguja" in Juego.mision, "Misión: subir a la Aguja (%s)" % Juego.mision)
	r.revisar(Juego.lugar_descanso.get("mapa", "") == CUSPIDE, "Descanso en la fuente de Cúspide")
	Juego.bonus_ataque = 3.0
	for n in ["Elite1", "Elite2", "Elite3", "Elite4", "Nino", "Sirviente1", "InvPlaca", "InvAltavoz", "InvInvernadero", "InvMirador", "InvFuente"]:
		await r.tocar(n)
	r.revisar(not r.mapa().get_node("Entidades/Semillas").visible, "Las semillas no se ven antes de hablar con Olmo")
	await r.tocar("Olmo")
	r.revisar(Juego.mision_activa("semillas_eve"), "Misión de Olmo activa")
	r.revisar(r.mapa().get_node("Entidades/Semillas").visible, "Aparecen las semillas en el jardín")
	await r.tocar("Semillas")
	r.revisar(Juego.tiene_objeto("semillas_eve"), "Encontró las Semillas de Eve")
	var curas := int(Juego.objetos.get("cura_80", 0))
	await r.tocar("Olmo")
	r.revisar(Juego.mision_completa("semillas_eve"), "Le llevó las semillas a Olmo")
	r.revisar(int(Juego.objetos.get("cura_80", 0)) == mini(curas + 2, Juego.max_objeto("cura_80")), "Olmo dio 2 Curas 80%")
	r.bot.compras = ["cura_80"]
	await r.tocar("Tendero")
	# Guardias y la puerta
	await r.tocar("PasoAguja")
	r.revisar(Juego.flag("guardia_alba_1_derrotado"), "Venció al Centinela Áureo")
	await r.tocar("PuertaAguja")
	r.revisar(Juego.flag("guardia_alba_2_derrotado"), "Venció al Centinela Solar")
	m = await r.tocar("PuertaAguja")
	r.revisar(Juego.flag("aguja_abierta"), "La puerta se abrió con los Códigos de Kael")
	r.revisar(m != null and m.nombre_mapa == "aguja_del_alba", "Entró a la Aguja del Alba")
	# Marcus
	r.bot.elecciones = [2]
	Juego.dormir()
	await r.tocar("Encuentro")
	r.revisar(Juego.flag("marcus_hablo"), "Marcus habló y le ofreció el trono")
	if not Juego.flag("juego_terminado"):
		print("   (el bot perdió contra Marcus; reintenta)")
		for intento in 3:
			Juego.dormir()
			var mm = r.mapa()
			if mm == null or mm.scene_file_path != AGUJA:
				await r.ir(AGUJA, "Trono")
			await r.tocar("Marcus")
			if Juego.flag("juego_terminado"):
				break
	m = r.mapa()
	r.revisar(Juego.flag("marcus_derrotado") and Juego.flag("juego_terminado"), "Venció a Marcus y vio el final")
	r.revisar(not Juego.flag("final_b"), "Final A (Kael perdonado)")
	r.revisar(m != null and m.nombre_mapa == "cuspide", "Después de los créditos vuelve a Cúspide")
	r.revisar(Juego.flag("postjuego_visto"), "Escena del post-juego")
	r.revisar("colección" in Juego.mision, "Misión del post-juego (%s)" % Juego.mision)
	r.revisar(Juego.guardar(), "Guarda en el post-juego")
	# Todo responde después del final
	for n in ["Elite1", "Elite2", "Elite3", "Elite4", "Nino", "Sirviente1", "InvPlaca", "InvAltavoz", "InvInvernadero", "InvMirador", "Olmo", "InvFuente"]:
		await r.tocar(n)
	m = await r.tocar("PuertaAguja")
	r.revisar(m != null and m.nombre_mapa == "aguja_del_alba", "Se puede volver a la Aguja")
	r.revisar(not m.get_node("Entidades/Marcus").visible, "Marcus ya no está")
	await r.tocar("Encuentro")
	await r.tocar("InvTrono")
	m = await r.tocar("SalidaSur")
	r.revisar(m != null and m.nombre_mapa == "cuspide", "Sale de la Aguja")
	r.bot.elecciones = [0]
	m = await r.tocar("Ascensor")
	r.revisar(m != null and m.nombre_mapa == "fortaleza_hierro", "Baja a la Fortaleza en el post-juego")
	m = await r.tocar("InvAscensor")
	r.revisar(m != null and m.nombre_mapa == "cuspide", "Sube otra vez a Cúspide")


## Si Pan ejecutó a Kael: otra bienvenida de Marcus, la puerta con los códigos y el final B.
func cuspide_ejecutado() -> void:
	Juego.preparar_prueba(6)
	await r.quieto()
	Juego.flags.erase("kael_perdonado")
	Juego.flags["kael_ejecutado"] = true
	Juego.bonus_ataque = 3.0
	await r.tocar("InvAscensor")
	await r.tocar("Elite2")
	await r.tocar("PuertaAguja")
	await r.tocar("PuertaAguja")
	var m = await r.tocar("PuertaAguja")
	r.revisar(m != null and m.nombre_mapa == "aguja_del_alba", "Entró a la Aguja")
	r.bot.elecciones = [0]
	for intento in 3:
		Juego.dormir()
		await r.tocar("Marcus")
		if Juego.flag("juego_terminado"):
			break
		await r.ir(AGUJA, "Trono")
	r.revisar(Juego.flag("final_b"), "Final B (Kael ejecutado)")
	m = r.mapa()
	r.revisar(m != null and m.nombre_mapa == "cuspide" and Juego.flag("postjuego_visto"), "Post-juego en Cúspide")
	for n in ["Elite2", "Elite3", "Nino", "Sirviente1", "Olmo"]:
		await r.tocar(n)


## Sin códigos de Kael ni Olmo: la puerta no abre. Con Olmo: el pasaje de servicio.
func puerta_sin_codigos() -> void:
	Juego.preparar_prueba(6)
	await r.quieto()
	Juego.objetos.erase("codigos_capital")
	Juego.bonus_ataque = 3.0
	await r.tocar("InvAscensor")
	await r.tocar("PuertaAguja")
	await r.tocar("PuertaAguja")
	var m = await r.tocar("PuertaAguja")
	r.revisar(m.nombre_mapa == "cuspide" and not Juego.flag("aguja_abierta"), "Sin códigos la puerta no abre")
	await r.tocar("Olmo")
	m = await r.tocar("PuertaAguja")
	r.revisar(m.nombre_mapa == "aguja_del_alba", "Con el pasaje de Olmo entra a la Aguja")


## El post-juego: las bestias del mirador solo aparecen después del final, y la colección cuenta bien.
func postjuego() -> void:
	Juego.preparar_prueba(6)
	await r.quieto()
	var m = await r.ir(CUSPIDE, "Fuente")
	var zona = m.get_node_or_null("Zonas/Mirador")
	if zona == null:
		zona = m.find_child("Mirador", true, false)
	r.revisar(zona != null, "Existe la zona del mirador")
	if zona:
		var punto: Vector2 = zona.global_position + Vector2(8, 8)
		r.revisar(not zona.contiene(punto), "Antes del final no hay bestias en el mirador")
		Juego.flags["juego_terminado"] = true
		r.revisar(zona.contiene(punto), "Después del final aparecen bestias en el mirador")
	var antes := Juego.especies_atrapadas()
	Juego.agregar_carta("heraldo_del_alba")
	r.revisar(Juego.especies_atrapadas() == antes + 1, "La colección cuenta una especie nueva (%d → %d)" % [antes, Juego.especies_atrapadas()])
	var i := Juego.indice_carta("heraldo_del_alba")
	Juego.mochila.remove_at(i)
	r.revisar(Juego.especies_atrapadas() == antes + 1, "Vender o soltar la carta no la borra de la colección")


## Equilibrio: Marcus contra el equipo de prueba de la Ciudad 6, SIN ataque extra.
func marcus_sin_ayuda() -> void:
	var ganadas := 0
	var vistas := {}
	var claves := {
		"humo": "humo", "candado": "candado", "piedra": "de piedra", "vapor": "vapor", "heraldo": "heraldo",
		"purificadora": "luz purificadora", "manipulacion": "manipulación", "frenesi": "frenesí", "espejo": "refleja",
	}
	var veces := int(OS.get_environment("VECES")) if OS.get_environment("VECES") != "" else 6
	for n in veces:
		Juego.preparar_prueba(6)
		await r.quieto()
		for f in ["cuspide_visitada", "aguja_abierta", "guardia_alba_1_derrotado", "guardia_alba_2_derrotado", "marcus_hablo", "aguja_visitada"]:
			Juego.flags[f] = true
		Juego.flags.erase("juego_terminado")
		await r.ir(AGUJA, "Trono")
		r.bot.registrar_mensajes = true
		r.bot.mensajes.clear()
		await r.tocar("Marcus")
		var gano := Juego.flag("marcus_derrotado")
		if gano:
			ganadas += 1
		for k in claves:
			for msj in r.bot.mensajes:
				if claves[k] in msj.to_lower():
					vistas[k] = true
					break
		print("   pelea %d: %s (%d mensajes)" % [n + 1, "GANA" if gano else "pierde", r.bot.mensajes.size()])
	print("   Marcus sin ayuda: el bot gana %d de %d" % [ganadas, veces])
	print("   mecánicas vistas: ", vistas.keys())
	for msj in r.bot.mensajes:
		print("     | ", msj)
	r.revisar(vistas.has("heraldo"), "Sale el Heraldo del Alba")


## Toca todo lo que se puede tocar en Cúspide y la Aguja, antes y después del final.
func cuspide_todo() -> void:
	Juego.preparar_prueba(6)
	await r.quieto()
	Juego.bonus_ataque = 3.0
	r.bot.elecciones = [1]
	for terminado in [false, true]:
		if terminado:
			for f in ["guardia_alba_1_derrotado", "guardia_alba_2_derrotado", "marcus_derrotado", "juego_terminado", "aguja_abierta", "cuspide_visitada"]:
				Juego.flags[f] = true
		await _tocar_todo(CUSPIDE, "Fuente", ["Ascensor", "PuertaAguja", "GuardiaAlba1", "GuardiaAlba2", "PasoAguja"])
		await _tocar_todo(AGUJA, "Sur", ["Marcus", "Encuentro", "SalidaSur"])


## Fotos de Cúspide, la Aguja y el final (correr SIN --headless, con xvfb-run).
func fotos_cuspide() -> void:
	Engine.time_scale = 1.0
	Juego.preparar_prueba(6)
	await r.quieto()
	for f in ["cuspide_visitada", "aguja_visitada"]:
		Juego.flags[f] = true
	DirAccess.make_dir_recursive_absolute(OS.get_user_data_dir() + "/fotos")
	var lugares := [
		[CUSPIDE, "Ascensor", Vector2(27.5, 38)], [CUSPIDE, "Fuente", Vector2(27.5, 25)], [CUSPIDE, "Aguja", Vector2(27.5, 11)],
		[CUSPIDE, "Fuente", Vector2(45, 33)], [CUSPIDE, "Fuente", Vector2(12, 25)], [CUSPIDE, "Fuente", Vector2(45, 8)],
		[AGUJA, "Sur", Vector2(14.5, 18)], [AGUJA, "Sur", Vector2(14.5, 9)],
	]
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
		img.save_png(OS.get_user_data_dir() + "/fotos/c6_%02d_%s.png" % [n, m.nombre_mapa])
		print("   foto ", n, " ", m.nombre_mapa)


## Fotos del final (A o B según la variable FINAL=b) y de la ilustración de llegada a Cúspide.
func fotos_final() -> void:
	Engine.time_scale = 1.0
	Juego.preparar_prueba(6)
	await r.quieto()
	DirAccess.make_dir_recursive_absolute(OS.get_user_data_dir() + "/fotos")
	if OS.get_environment("FINAL") == "b":
		Juego.flags.erase("kael_perdonado")
		Juego.flags["kael_ejecutado"] = true
	Juego.flags["final_b"] = Juego.flag("kael_ejecutado")
	Juego.cambiar_escena("res://escenas/final.tscn")
	var n := 0
	while r.mapa() == null and n < 60:
		await _esperar(1.5)
		n += 1
		var img: Image = r.get_viewport().get_texture().get_image()
		img.save_png(OS.get_user_data_dir() + "/fotos/final_%02d.png" % n)
	r.revisar(r.mapa() != null and r.mapa().nombre_mapa == "cuspide", "El final termina en Cúspide")


## Fotos del combate contra Marcus y contra un guardia (fondos y criaturas nuevas).
func fotos_combate() -> void:
	Engine.time_scale = 1.0
	Juego.preparar_prueba(6)
	await r.quieto()
	DirAccess.make_dir_recursive_absolute(OS.get_user_data_dir() + "/fotos")
	for f in ["cuspide_visitada", "aguja_abierta", "guardia_alba_1_derrotado", "guardia_alba_2_derrotado", "marcus_hablo", "aguja_visitada"]:
		Juego.flags[f] = true
	var m = await r.ir(AGUJA, "Trono")
	for paso in 1:
		r.bot.pausa_combate = true
		m = r.mapa()
		m.correr(Historia.ejecutar.bind("marcus", m.get_node("Entidades/Marcus")))
		for n in 6:
			await _esperar(1.5)
			var img: Image = r.get_viewport().get_texture().get_image()
			img.save_png(OS.get_user_data_dir() + "/fotos/combate_%d%d.png" % [paso, n])
		r.bot.pausa_combate = false
		Juego.bonus_ataque = 5.0
		await r.quieto()


const BASTION := "res://escenas/mapas/bastion_oxido.tscn"


## Equilibrio: Rictus (Ciudad 1) contra un equipo normal de esa altura del juego, SIN ayuda.
## EQUIPO=bailarina agrega una Bailarina Eléctrica (la que recomiendan los vecinos).
func rictus_sin_ayuda() -> void:
	var ganadas := 0
	var veces := int(OS.get_environment("VECES")) if OS.get_environment("VECES") != "" else 6
	for n in veces:
		Juego.preparar_prueba(1)
		await r.quieto()
		Juego.mochila = []
		for par in [["gato_mutado", 3], ["oso_de_escoria", 2], ["aves_negras", 1]]:
			for k in par[1]:
				Juego.agregar_carta(par[0])
		if OS.get_environment("EQUIPO") == "bailarina":
			Juego.agregar_carta("bailarina_electrica")
		Juego.dormir()
		for f in ["bastion_visitado", "escena_rictus_vista", "guardia_1_derrotado", "guardia_2_derrotado"]:
			Juego.flags[f] = true
		Juego.tormenta = false
		var m = await r.ir(BASTION, "Puerta")
		r.bot.registrar_mensajes = true
		r.bot.mensajes.clear()
		await r.tocar("Rictus")
		var gano := Juego.flag("rictus_derrotado_combate") or Juego.flag("rictus_derrotado")
		if gano:
			ganadas += 1
		print("   pelea %d: %s" % [n + 1, "GANA" if gano else "pierde"])
	print("   Rictus sin ayuda: el bot gana %d de %d" % [ganadas, veces])
	for msj in r.bot.mensajes.slice(0, 80):
		print("     | ", msj)


## Equilibrio de TODOS los jefes y guardias: cada pelea varias veces (VECES, por defecto 4) con el equipo
## de prueba de esa parte del juego (PRUEBA_EQUIPOS) y SIN ayuda. JEFES=rictus,vesper limita la lista.
func jefes() -> void:
	var H = Historia
	var M := "res://escenas/mapas/"
	# [nombre, ciudad del menú de prueba, mapa, entrada, pelea, banderas que se borran, banderas que se ponen]
	var lista := [
		["recluta", 0, M + "superficie.tscn", "Escotilla", H._pelear_con_recluta, ["recluta_derrotado"], []],
		["guardia_1", 1, M + "bastion_oxido.tscn", "Puerta", H._guardia.bind("guardia_1"), [], ["bastion_visitado"]],
		["guardia_2", 1, M + "bastion_oxido.tscn", "Puerta", H._guardia.bind("guardia_2"), [], ["bastion_visitado"]],
		["rictus", 1, M + "bastion_oxido.tscn", "Puerta", H._pelear_con_rictus, [], ["bastion_visitado"]],
		["cazador", 2, M + "autopista.tscn", "Oeste", H._cazador.bind(false), ["cazador_derrotado"], []],
		["guardia_lab_1", 2, M + "sumidero.tscn", "Escalera", H._guardia_lab.bind("guardia_lab_1"), [], ["sumidero_visitado"]],
		["guardia_lab_2", 2, M + "sumidero.tscn", "Escalera", H._guardia_lab.bind("guardia_lab_2"), [], ["sumidero_visitado"]],
		["vesper", 2, M + "sumidero.tscn", "Escalera", H._pelear_con_vesper, [], ["sumidero_visitado"]],
		["patrullero", 3, M + "paso_smog.tscn", "Oeste", H.neon._patrullero, ["patrullero_derrotado"], []],
		["guardia_neon_1", 3, M + "ciudad_neon.tscn", "Sur", H.neon._guardia_neon.bind("guardia_neon_1"), [], ["neon_visitado"]],
		["guardia_neon_2", 3, M + "ciudad_neon.tscn", "Sur", H.neon._guardia_neon.bind("guardia_neon_2"), [], ["neon_visitado"]],
		["silas", 3, M + "ciudad_neon.tscn", "Sur", H.neon._pelear_con_silas, [], ["neon_visitado"]],
		["recaudador", 4, M + "bosque_calcinado.tscn", "Oeste", H.valle._recaudador, ["recaudador_derrotado"], []],
		["kael", 4, M + "valle_ceniza.tscn", "Sur", H.valle._pelear_con_kael, [], []],
		["bandido", 5, M + "canon_helado.tscn", "Sur", H.fortaleza._bandido.bind(false), [], []],
		["bandida", 5, M + "canon_helado.tscn", "Sur", H.fortaleza._bandida, [], []],
		["guardia_hierro_1", 5, M + "fortaleza_hierro.tscn", "Patio", H.fortaleza._guardia.bind("guardia_hierro_1"), [], ["fortaleza_visitada", "convoy_visto"]],
		["guardia_hierro_2", 5, M + "fortaleza_hierro.tscn", "Patio", H.fortaleza._guardia.bind("guardia_hierro_2"), [], ["fortaleza_visitada", "convoy_visto"]],
		["valera", 5, M + "fortaleza_hierro.tscn", "Comandancia", H.fortaleza.pelear_con_valera, [], ["fortaleza_visitada", "convoy_visto"]],
		["guardia_alba_1", 6, CUSPIDE, "Fuente", H.cuspide._guardia.bind("guardia_alba_1"), [], ["cuspide_visitada"]],
		["guardia_alba_2", 6, CUSPIDE, "Fuente", H.cuspide._guardia.bind("guardia_alba_2"), [], ["cuspide_visitada"]],
		["marcus", 6, AGUJA, "Trono", H.cuspide.pelear_con_marcus, [], ["cuspide_visitada", "aguja_visitada", "marcus_hablo"]],
	]
	var solo: Array = OS.get_environment("JEFES").split(",", false)
	var veces := int(OS.get_environment("VECES")) if OS.get_environment("VECES") != "" else 4
	Engine.set_meta("sin_focos", true)
	var resumen: Array[String] = []
	for j in lista:
		if not solo.is_empty() and not j[0] in solo:
			continue
		var ganadas := 0
		for n in veces:
			if j[1] == 0:   # el prólogo: solo el Gato recién atrapado
				Juego.preparar_prueba(1)
				await r.quieto()
				Juego.mochila = []
				Juego.agregar_carta("gato_mutado")
				Juego.flags.erase("recluta_derrotado")
				Juego.bonus_ataque = 0.0
			else:
				Juego.preparar_prueba(j[1])
				await r.quieto()
			if j[0] == "rictus":   # lo que dicen en Bastión: "si consigues una Bailarina, ese Titán va a temblar"
				for k in 2:
					Juego.agregar_carta("bailarina_electrica")
			for f in j[5]:
				Juego.flags.erase(f)
			for f in j[6]:
				Juego.flags[f] = true
			Juego.tormenta = false
			Juego.dormir()
			var m = await r.ir(j[2], j[3])
			r.bot.ultimo_resultado = ""
			m.correr(j[4])
			await r.get_tree().process_frame
			await r.quieto()
			if r.bot.ultimo_resultado == "victoria":
				ganadas += 1
			elif r.bot.ultimo_resultado == "":
				r.revisar(false, "%s: no hubo combate" % j[0])
		var linea := "%-16s gana %d de %d" % [j[0], ganadas, veces]
		resumen.append(linea)
		print("   >> ", linea)
	Engine.remove_meta("sin_focos")
	print("   ===== RESUMEN =====")
	for l in resumen:
		print("   ", l)


## Foto de cada mapa ENTERO (cámara alejada, sin HUD), para ver qué partes quedaron vacías.
## Correr SIN --headless (xvfb-run). Se guardan en user://fotos/mapa_<nombre>.png
func mapas_enteros() -> void:
	Engine.time_scale = 1.0
	Juego.preparar_prueba(6)
	await r.quieto()
	Engine.set_meta("sin_focos", true)
	DirAccess.make_dir_recursive_absolute(OS.get_user_data_dir() + "/fotos")
	for ruta in Juego.MAPAS:
		var nombre: String = ruta.get_file().get_basename()
		if OS.get_environment("MAPAS") != "" and not nombre in OS.get_environment("MAPAS").split(","):
			continue
		var m = await r.ir(ruta, "")
		if m == null:
			continue
		var usado: Rect2i = m.suelo.get_used_rect()
		var tam := Vector2(usado.size) * 16.0
		var vista: Vector2 = r.get_viewport().get_visible_rect().size
		var cam: Camera2D = m.pan.get_node("Camara")
		cam.limit_left = -100000; cam.limit_top = -100000; cam.limit_right = 100000; cam.limit_bottom = 100000
		cam.position_smoothing_enabled = false
		cam.zoom = Vector2.ONE
		cam.top_level = true
		cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
		m.hud.visible = false
		for c in cam.get_children():
			if c is CanvasItem:
				c.visible = false
		var origen := Vector2(usado.position) * 16.0
		var y := 0.0
		var fila := 0
		while y < tam.y:
			var x := 0.0
			var col := 0
			while x < tam.x:
				cam.global_position = origen + Vector2(x, y)
				await _esperar(0.35)
				var img: Image = r.get_viewport().get_texture().get_image()
				img.save_png(OS.get_user_data_dir() + "/fotos/mapa_%s_%d_%d.png" % [nombre, fila, col])
				x += vista.x
				col += 1
			y += vista.y
			fila += 1
		print("   foto ", nombre, " ", usado.size)
	Engine.remove_meta("sin_focos")
