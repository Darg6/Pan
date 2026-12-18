extends RefCounted
## CIUDAD 5: el Cañón Helado y la Fortaleza de Hierro (Valera, La Ejecutora).
## Lo llama scripts/historia.gd (al entrar a estos mapas, en sus eventos y después de sus combates).
## Los TEXTOS están en datos/dialogos.json.
##
## Cañón Helado (salida norte de Valle Ceniza):
##   - Viento que corta, nieve y lagunas congeladas. Bandidos de Valera roban a los que escapan
##     (uno embosca a Pan desde detrás de un pino). Mateo, un camionero que escapó, cuenta cómo es adentro.
##   - Al norte, el portón mecanizado. Un foco barre la nieve. Pan entra escondido detrás del camión
##     de suministros; después entra y sale por la rejilla del desagüe.
## Fortaleza de Hierro:
##   - Ley marcial: los trabajadores no hablan ni levantan la vista ("El trabajador tiembla...").
##     Altavoces con órdenes robóticas. Dos focos barren el patio de formación: si alumbran a Pan,
##     un francotirador dispara de advertencia (la carta del frente pierde vida) y Pan vuelve atrás.
##   - Misiones: "El inhibidor de Ilse" (3 bobinas de cobre = Inhibidor de Señal: el Destino Letal del
##     Oráculo tarda un turno más) y "La ración de Ari" (una Piña en lata = el ángulo ciego de los focos).
##   - Remy vende contrabando por el ducto de la lavandería. La doctora Ilse te deja dormir en la enfermería.
##   - Dos guardias en la comandancia y luego Valera: Ley Marcial (curas de más del 50% bloqueadas),
##     Cazador que carga un golpe, Aves (5 picotazos), Enjambre que destruye tu defensa y el Oráculo.
##   - Al ganar: los francotiradores bajan los rifles, los trabajadores levantan la vista (+10% de ataque)
##     y se abre el ascensor de carga hacia Cúspide.

const NIVELES_VALERA := [6, 6, 7, 7]   # Cazador, Aves, Enjambre, Oráculo (el GDD dice 8, 8, 9, 9)
const BOBINAS := ["Bobina1", "Bobina2", "Bobina3"]

var h: Node   # el autoload Historia


func _init(historia: Node) -> void:
	h = historia


func decir(id) -> void:
	await h.decir(id)


func _libre(id: String) -> void:
	await h._decir_libre(id, "fortaleza_liberada")


## Dice el diálogo según lo que pasó con Kael: "<id>_perdon", "<id>_ejecutado" o "<id>".
func _segun_kael(id: String) -> void:
	for sufijo in [["kael_perdonado", "_perdon"], ["kael_ejecutado", "_ejecutado"]]:
		if Juego.flag(sufijo[0]) and Juego.dialogos.has(id + sufijo[1]):
			await decir(id + sufijo[1])
			return
	await decir(id)


func mision_despues() -> String:
	return "Sube por el ascensor de carga (noreste de la Fortaleza) hacia Cúspide, la ciudad de Marcus."


# ---------------------------------------------------------------------------
# Al entrar a los mapas
# ---------------------------------------------------------------------------

func al_entrar_mapa(nombre: String) -> void:
	match nombre:
		"canon_helado":
			if not Juego.flag("canon_visitado"):
				Juego.flags["canon_visitado"] = true
				await decir("canon_llegada")
				if not Juego.flag("fortaleza_visitada"):
					h.poner_mision("Sube por el Cañón Helado hacia el norte, hasta la Fortaleza de Hierro.")
		"fortaleza_hierro":
			if not Juego.flag("fortaleza_visitada"):
				await _llegada_fortaleza()


func _llegada_fortaleza() -> void:
	Juego.flags["fortaleza_visitada"] = true
	Juego.lugar_descanso = { "mapa": h.FORTALEZA, "entrada": "Enfermeria" }
	await decir("fortaleza_llegada")
	var soldado: Node2D = h._nodo("Soldado1")
	if soldado:
		h.mapa.pan.mirar_a(soldado.position)
	await decir("fortaleza_altavoz")
	await h.mapa.pan.caminar_a(h._px(29.5, 40))
	h.mapa.pan.mirar_a(h._px(10, 30))
	await decir("fortaleza_trabajadores")
	h.poner_mision("Cruza el patio sin que te vean los focos y vence a los guardias de la comandancia (norte).")
	Juego.guardar_pronto = true


# ---------------------------------------------------------------------------
# Eventos. Devuelve false si el evento no es de esta ciudad.
# ---------------------------------------------------------------------------

func ejecutar(evento: String, nodo: Node) -> bool:
	match evento:
		# --- Cañón Helado ---
		"salida_canon_sur":
			await h.mapa.hud.fundido(true, 0.4)
			Juego.ir_a_mapa(h.VALLE, "Norte")
		"entrar_fortaleza":
			await _entrar_fortaleza()
		"foco_canon":
			await _foco_canon()
		"mateo":
			await _mateo()
		"emboscada_canon":
			await _bandido(true)
		"bandido":
			await _bandido(false)
		"bandida":
			await _bandida()
		"inv_porton", "inv_laguna", "inv_cruz_nieve":
			await _libre(evento)

		# --- Fortaleza de Hierro ---
		"salida_fortaleza_sur":
			await decir("salida_desague")
			await h.mapa.hud.fundido(true, 0.4)
			Juego.ir_a_mapa(h.CANON, "Norte")
		"foco_fortaleza":
			await _foco_fortaleza(nodo)
		"trabajador":
			await _trabajador()
		"trabajador_bobina":
			await _trabajador_bobina()
		"soldado":
			await _libre("soldado")
		"tienda_fortaleza":
			if not Juego.flag("hablo_remy"):
				Juego.flags["hablo_remy"] = true
				await _segun_kael("remy")
			elif Juego.flag("fortaleza_liberada"):
				await decir("remy_libre")
			await h.mapa.hud.abrir_tienda("Contrabando de Remy", load("res://scripts/tienda_ui.gd").SURTIDO_FORTALEZA)
		"cama_fortaleza":
			await _cama()
		"ilse":
			await _ilse()
		"bobina":
			await _bobina(nodo)
		"ari":
			await _ari()
		"tomas":
			await _libre("tomas")
		"inv_letrero_ley", "inv_altavoz_hierro", "inv_taller", "inv_pabellon", "inv_muro_nombres":
			await _libre(evento)
		"guardia_hierro_1", "guardia_hierro_2":
			await _guardia(evento)
		"paso_comandancia":
			if not Juego.flag("guardia_hierro_1_derrotado"):
				await _guardia("guardia_hierro_1", true)
			elif not Juego.flag("guardia_hierro_2_derrotado"):
				await _guardia("guardia_hierro_2", true)
		"valera":
			await _valera()
		"ascensor":
			await _ascensor()
		_:
			return false
	return true


func despues_de_combate(evento: String, resultado: String) -> bool:
	match evento:
		"bandido":
			if resultado == "victoria":
				Juego.flags["bandido_derrotado"] = true
				h.mapa.refrescar()
				await decir("bandido_derrotado")
		"bandida":
			if resultado == "victoria":
				Juego.flags["bandida_derrotada"] = true
				h.mapa.refrescar()
				await decir("bandida_derrotada")
		"guardia_hierro_1", "guardia_hierro_2":
			if resultado == "victoria":
				Juego.flags[evento + "_derrotado"] = true
				h.mapa.refrescar()
				await decir(evento + "_derrotado")
				await _guardias_vencidos()
		"valera":
			if resultado == "victoria":
				await _victoria_valera()
		_:
			return false
	return true


# ---------------------------------------------------------------------------
# Cañón Helado
# ---------------------------------------------------------------------------

## La primera vez Pan se cuela detrás del camión de suministros. Después entra por el desagüe.
func _entrar_fortaleza() -> void:
	if Juego.flag("convoy_visto") or Juego.flag("fortaleza_liberada"):
		if not Juego.flag("fortaleza_liberada"):
			await decir("entrar_desague")
		await h.mapa.hud.fundido(true, 0.4)
		Juego.ir_a_mapa(h.FORTALEZA, "Sur")
		return
	await decir("porton_cerrado")
	# El camión de suministros sube por el sendero... y Pan se esconde detrás
	Juego.flags["convoy_escena"] = true
	h.mapa.refrescar()
	var camion: Node2D = h._nodo("CamionConvoy")
	Sonido.efecto("metal", 0.6)
	if camion:
		camion.position = h.mapa.pan.global_position + Vector2(0, 150)
		var t: Tween = h.mapa.create_tween()
		t.tween_property(camion, "position", h.mapa.pan.global_position + Vector2(36, 8), 2.0).set_trans(Tween.TRANS_SINE)
		await t.finished
	await decir("convoy")
	Sonido.efecto("puerta", 0.7)
	await h.mapa.hud.fundido(true, 0.8)
	Juego.flags["convoy_visto"] = true
	Juego.flags["convoy_escena"] = false
	Juego.ir_a_mapa(h.FORTALEZA, "Sur")


## Un foco alumbra a Pan frente al portón: se tira a la nieve y retrocede.
func _foco_canon() -> void:
	Sonido.efecto("alerta", 1.3)
	h.mapa.hud.mostrar_aviso("¡Un foco! Pan se tira a la nieve.")
	await h.mapa.retroceder_pan(Vector2.DOWN, 40.0)


func _mateo() -> void:
	if Juego.flag("hablo_mateo"):
		await _libre("mateo_otra")
		return
	Juego.flags["hablo_mateo"] = true
	await _segun_kael("mateo")
	Juego.dar_objeto("cura_50", 2)
	Sonido.efecto("objeto")
	await decir([{ "quien": "", "texto": "Mateo te dio 2 Curas 50%." }])


## Bandido del cañón: sale de detrás de un pino y ataca primero (emboscada).
func _bandido(es_emboscada: bool) -> void:
	if Juego.flag("bandido_derrotado"):
		return
	if es_emboscada and Juego.flag("bandido_visible"):
		return
	Juego.flags["bandido_visible"] = true
	h.mapa.refrescar()
	var b: Node2D = h._nodo("Bandido")
	if b:
		h.mapa.pan.mirar_a(b.position)
		if es_emboscada:
			Sonido.efecto("alerta")
			var destino := b.position
			b.position += Vector2(-30, 0)
			var t: Tween = h.mapa.create_tween()
			t.tween_property(b, "position", destino, 0.25)
			await t.finished
	await decir("bandido" if es_emboscada else "bandido_otra")
	if not Juego.hay_cartas_vivas():
		await decir("sin_cartas_pelea")
		await h.mapa.retroceder_pan(Vector2.DOWN, 18.0)
		return
	await h.mapa.iniciar_combate({
		"tipo": "entrenador",
		"evento": "bandido",
		"fondo": "canon",
		"emboscada": es_emboscada,
		"tactico": true,
		"curas": 1,
		"botin": { "monedas": 140, "reliquias": 4 },
		"entrenador": { "nombre": "Bandido del Cañón", "sprite": "res://arte/personajes/bandido_combate.png" },
		"equipo": [{ "id": "cazador_camuflado", "nivel": 5 }, { "id": "lobo_de_ceniza", "nivel": 5 }],
		"frases": {
			"inicio": "Todo lo que llevas... es de Valera ahora.",
			"golpe": "¡Ja! El frío te pone lento.",
			"derrota": "¡Bah! ¡Quédate con tu nieve!",
		},
	})


## La bandida del lago congelado (pelea opcional con buen botín).
func _bandida() -> void:
	if Juego.flag("bandida_derrotada"):
		return
	var b: Node2D = h._nodo("Bandida")
	if b:
		h.mapa.pan.mirar_a(b.position)
	await decir("bandida")
	var opcion: int = await h.mapa.hud.elegir("¿Pelear con la bandida?", ["Pelear", "Ahora no"])
	if opcion != 0:
		await h.mapa.retroceder_pan(Vector2.DOWN, 14.0)
		return
	if not Juego.hay_cartas_vivas():
		await decir("sin_cartas_pelea")
		return
	await h.mapa.iniciar_combate({
		"tipo": "entrenador",
		"evento": "bandida",
		"fondo": "canon",
		"tactico": true,
		"curas": 1,
		"potenciadores": 1,
		"botin": { "monedas": 180, "reliquias": 5 },
		"entrenador": { "nombre": "Bandida Escarcha", "sprite": "res://arte/personajes/bandido_combate.png" },
		"equipo": [{ "id": "aves_negras", "nivel": 5 }, { "id": "enjambre_mecanico", "nivel": 5 }, { "id": "oraculo_de_hueso", "nivel": 5 }],
		"frases": {
			"inicio": "El hielo guarda secretos. Tú vas a ser uno.",
			"golpe": "Crac. Como el hielo.",
			"pierde": "Siguiente.",
			"derrota": "Tómalo... y vete antes de que se rompa el lago.",
		},
	})


# ---------------------------------------------------------------------------
# Fortaleza de Hierro
# ---------------------------------------------------------------------------

## Un foco del patio alumbró a Pan: alarma, disparo de advertencia y de vuelta a la entrada del patio.
func _foco_fortaleza(_foco: Node) -> void:
	Juego.flags["alarmas"] = int(Juego.flags.get("alarmas", 0)) + 1
	Sonido.efecto("alerta", 0.9)
	var t: Tween = h.mapa.create_tween()
	for i in 3:
		t.tween_property(h.mapa.hud.transicion, "color", Color(0.9, 0.1, 0.1, 0.35), 0.12)
		t.tween_property(h.mapa.hud.transicion, "color", Color(0.9, 0.1, 0.1, 0.0), 0.12)
	await t.finished
	await decir("foco_alarma")
	Sonido.efecto("disparo")
	var i := Juego.carta_al_frente()
	if i >= 0:
		var carta: Dictionary = Juego.mochila[i]
		var danio := mini(carta["hp"] - 1, maxi(1, Juego.hp_max_carta(carta) / 10))
		if danio > 0:
			carta["hp"] -= danio
			h.mapa.hud.mostrar_aviso("Disparo de advertencia: %s pierde %d de vida." % [Juego.criaturas[carta["id"]]["nombre"], danio])
	await h.mapa.hud.fundido(true, 0.3)
	h.mapa.pan.global_position = h._px(29.5, 39)
	h.mapa.pan.get_node("Camara").reset_smoothing()
	await h.mapa.hud.fundido(false, 0.3)
	if int(Juego.flags["alarmas"]) == 1:
		await decir("foco_consejo")


## Los trabajadores no hablan (GDD). Si ya es libre, levantan la vista.
func _trabajador() -> void:
	if Juego.flag("fortaleza_liberada"):
		await decir(["trabajador_libre_1", "trabajador_libre_2", "trabajador_libre_3"].pick_random())
	elif Juego.flag("kael_ejecutado") and randf() < 0.3:
		await decir("trabajador_ejecutado")
	else:
		await decir("trabajador")


## Un trabajador deja caer una bobina "sin querer" (si Pan busca bobinas para Ilse).
func _trabajador_bobina() -> void:
	if Juego.flag("fortaleza_liberada"):
		await decir("trabajador_libre_1")
		return
	if not Juego.flag("mision_ilse") or Juego.flag("bobina_Bobina1"):
		await decir("trabajador")
		return
	Juego.flags["bobina_Bobina1"] = true
	await decir("trabajador_bobina")
	await _contar_bobina()


func _bobina(nodo: Node) -> void:
	if nodo == null:
		return
	Juego.flags["bobina_" + str(nodo.name)] = true
	h.mapa.refrescar()
	await decir("bobina")
	await _contar_bobina()


func _bobinas() -> int:
	var n := 0
	for b in BOBINAS:
		if Juego.flag("bobina_" + b):
			n += 1
	return n


func _mision_ilse() -> String:
	return "El inhibidor de Ilse: junta 3 bobinas de cobre (%d/3). Un trabajador del taller, las perreras y el patio de entrada." % _bobinas()


func _contar_bobina() -> void:
	Sonido.efecto("objeto")
	if Juego.mision_activa("inhibidor_ilse"):
		Juego.misiones["inhibidor_ilse"]["titulo"] = _mision_ilse()
	await decir([{ "quien": "", "texto": "Bobinas de cobre: %d de 3." % _bobinas() }])


## La doctora Ilse: arma el Inhibidor de Señal con 3 bobinas (el Destino Letal tarda un turno más).
func _ilse() -> void:
	if Juego.mision_completa("inhibidor_ilse"):
		await _libre("ilse_despues")
		return
	if not Juego.mision_activa("inhibidor_ilse"):
		await _segun_kael("ilse_pide")
		Juego.flags["mision_ilse"] = true
		Juego.empezar_mision("inhibidor_ilse", _mision_ilse())
		h.mapa.refrescar()
		h.mapa.hud.mostrar_aviso("Nueva misión: El inhibidor de Ilse")
		if _bobinas() < 3:
			return
	if _bobinas() < 3:
		await decir("ilse_espera")
		await decir([{ "quien": "", "texto": "(Llevas %d de 3 bobinas.)" % _bobinas() }])
		return
	Juego.completar_mision("inhibidor_ilse")
	Juego.dar_objeto("inhibidor", 1)
	Sonido.efecto("objeto")
	await decir("ilse_inhibidor")
	await decir([{ "quien": "", "texto": "Recibiste el Inhibidor de Señal. Contra el Oráculo, el Destino Letal tarda un turno más." }])


## La ración de Ari: el niño no ha comido. Con una Piña en lata te muestra el ángulo ciego de los focos.
func _ari() -> void:
	if Juego.flag("ari_angulo_ciego"):
		await _libre("ari_despues")
		return
	if not Juego.mision_activa("racion_ari"):
		await decir("ari_pide")
		Juego.empezar_mision("racion_ari", "La ración de Ari: llévale una Piña en lata (la venden en las tiendas).")
		h.mapa.hud.mostrar_aviso("Nueva misión: La ración de Ari")
	if not Juego.tiene_objeto("racion"):
		await decir("ari_espera")
		return
	var opcion: int = await h.mapa.hud.elegir("¿Darle una Piña en lata a Ari?", ["Dársela", "Ahora no"])
	if opcion != 0:
		return
	Juego.usar_objeto("racion")
	Juego.completar_mision("racion_ari")
	Juego.flags["ari_angulo_ciego"] = true
	h.mapa.refrescar()
	await decir("ari_gracias")
	h.mapa.hud.mostrar_aviso("Los focos ya no te encuentran tan fácil.")


func _cama() -> void:
	Juego.lugar_descanso = { "mapa": h.FORTALEZA, "entrada": "Enfermeria" }
	if Juego.flag("fortaleza_liberada") or Juego.mision_completa("inhibidor_ilse"):
		await h._dormir("cama_fortaleza_gratis")
	elif Juego.monedas >= 10:
		Juego.monedas -= 10
		await h._dormir("cama_fortaleza")
	else:
		await h._dormir("cama_fortaleza_fiada")


func _guardia(evento: String, al_pasar := false) -> void:
	if Juego.flag(evento + "_derrotado") or Juego.flag("fortaleza_liberada"):
		return
	Sonido.efecto("alerta")
	var guardia: Node2D = h._nodo("GuardiaHierro1" if evento == "guardia_hierro_1" else "GuardiaHierro2")
	if guardia:
		h.mapa.pan.mirar_a(guardia.position)
	if al_pasar:
		await decir("paso_comandancia")
	await decir(evento)
	if not Juego.hay_cartas_vivas():
		await decir("sin_cartas_pelea")
		await h.mapa.retroceder_pan(Vector2.DOWN, 18.0)
		return
	var datos := {
		"tipo": "entrenador",
		"evento": evento,
		"fondo": "fortaleza",
		"tactico": true,
		"curas": 1,
		"potenciadores": 1,
		"intervencion": "francotirador",
		"intervencion_cada": 4,
	}
	if evento == "guardia_hierro_1":
		datos["botin"] = { "monedas": 130, "reliquias": 3 }
		datos["entrenador"] = { "nombre": "Sargento Ferro", "sprite": "res://arte/personajes/soldado_combate.png" }
		datos["equipo"] = [{ "id": "aves_negras", "nivel": 5 }, { "id": "enjambre_mecanico", "nivel": 5 }, { "id": "lobo_de_ceniza", "nivel": 5 }]
		datos["frases"] = { "inicio": "Preso fuera de su celda. Procedimiento: neutralizar.", "golpe": "Disciplina.",
			"pierde": "Reemplazo.", "derrota": "...Informaré a la comandante." }
	else:
		datos["potenciadores"] = 2
		datos["botin"] = { "monedas": 150, "reliquias": 4 }
		datos["entrenador"] = { "nombre": "Cabo Brasa", "sprite": "res://arte/personajes/soldado_combate.png" }
		datos["equipo"] = [{ "id": "cazador_camuflado", "nivel": 5 }, { "id": "oraculo_de_hueso", "nivel": 5 },
			{ "id": "lobo_de_ceniza", "nivel": 6 }]
		datos["frases"] = { "inicio": "Nadie sube a la comandancia. Nadie.", "golpe": "Así aprenden.",
			"pierde": "¡Siguiente!", "derrota": "Valera... me va a fusilar." }
	await h.mapa.iniciar_combate(datos)


## Cuando caen los dos guardias, Valera baja de la comandancia.
func _guardias_vencidos() -> void:
	if not (Juego.flag("guardia_hierro_1_derrotado") and Juego.flag("guardia_hierro_2_derrotado")):
		h.poner_mision("Vence al otro guardia de la comandancia.")
		return
	if Juego.flag("valera_espera"):
		return
	Juego.flags["valera_espera"] = true
	h.mapa.refrescar()
	var valera: Node2D = h._nodo("Valera")
	if valera:
		Sonido.efecto("puerta", 0.6)
		valera.modulate.a = 0.0
		var t: Tween = h.mapa.create_tween()
		t.tween_property(valera, "modulate:a", 1.0, 0.6)
		await t.finished
		h.mapa.pan.mirar_a(valera.position)
	await _segun_kael("valera_aparece")
	h.poner_mision("Prepárate (Ley Marcial: no sirven las curas de más del 50%) y enfrenta a Valera en la comandancia.")
	Juego.guardar_pronto = true


func _valera() -> void:
	if Juego.flag("valera_derrotada"):
		return
	var valera: Node2D = h._nodo("Valera")
	if valera:
		h.mapa.pan.mirar_a(valera.position)
	if not Juego.flag("valera_hablo"):
		Juego.flags["valera_hablo"] = true
		await decir("valera_reto")
	else:
		await decir("valera_reto_otra")
	if not Juego.hay_cartas_vivas():
		await decir("sin_cartas_pelea")
		await h.mapa.retroceder_pan(Vector2.DOWN, 18.0)
		return
	await pelear_con_valera()


func pelear_con_valera() -> void:
	await h.mapa.iniciar_combate({
		"tipo": "entrenador",
		"evento": "valera",
		"fondo": "fortaleza",
		"musica": "valera",
		"comandante": true,
		"tactico": true,
		"ley_marcial": true,
		"potenciadores": 1,
		"entrenador": { "nombre": "Valera", "sprite": "res://arte/personajes/valera_combate.png" },
		"equipo": [
			{ "id": "cazador_camuflado", "nivel": NIVELES_VALERA[0], "carga_golpe": true },
			{ "id": "aves_negras", "nivel": NIVELES_VALERA[1] },
			{ "id": "enjambre_mecanico", "nivel": NIVELES_VALERA[2], "desmantelar": true },
			{ "id": "oraculo_de_hueso", "nivel": NIVELES_VALERA[3] },
		],
		"frases": {
			"inicio": "Anomalía detectada. Procedo a corregirla.",
			"golpe": "Previsto.",
			"pierde": "Pérdida aceptable.",
			"ultima": ["Última unidad. Cumple la orden."],
			"derrota": "...Error de cálculo.",
		},
	})


## Valera cae: los francotiradores bajan los rifles y la Fortaleza levanta la vista.
func _victoria_valera() -> void:
	Juego.flags["valera_derrotada"] = true
	Sonido.musica("")
	h.mapa.refrescar()
	var valera: Node2D = h._nodo("Valera")
	if valera:
		valera.visible = true
		h.mapa.pan.mirar_a(valera.position)
	await _segun_kael("valera_derrotada")
	# Valera ordena disparar... y nadie dispara
	Sonido.efecto("alerta", 0.7)
	await decir("valera_fuego")
	await h.mapa.get_tree().create_timer(1.0).timeout
	Sonido.efecto("metal", 0.8)
	await decir("francotiradores_bajan")
	if valera:
		var t: Tween = h.mapa.create_tween()
		t.tween_property(valera, "modulate:a", 0.0, 0.8)
		await t.finished
	await decir("valera_celda")
	await _celebracion()


const MULTITUD := ["trabajador_mapa", "trabajadora_mapa", "ilse_mapa", "tomas_mapa", "ari_mapa", "remy_mapa",
	"trabajador_mapa", "trabajadora_mapa", "trabajador_mapa", "trabajadora_mapa", "trabajador_mapa", "trabajadora_mapa",
	"trabajador_mapa", "trabajadora_mapa", "trabajador_mapa", "trabajadora_mapa"]


func _celebracion() -> void:
	await h.mapa.hud.fundido(true, 0.6)
	Juego.flags["fortaleza_liberada"] = true
	Juego.flags["valera_espera"] = false
	h.poner_mision("¡La Fortaleza de Hierro es libre!")
	h.mapa.refrescar()
	h.mapa.actualizar_ambiente(0.1)
	var ocultos: Array = []
	for n in ["Ilse", "Tomas", "Ari", "Remy"]:
		var v: Node2D = h._nodo(n)
		if v and v.visible:
			v.visible = false
			ocultos.append(v)
	var centro: Vector2 = h._px(29.5, 24)
	h.mapa.pan.global_position = centro
	h.mapa.pan.mirar_a(centro + Vector2.DOWN)
	h.mapa.pan.get_node("Camara").reset_smoothing()
	var gente: Array = h._armar_multitud(centro, MULTITUD)
	await h.mapa.get_tree().create_timer(0.2).timeout
	h.mapa.hud.fundido(false, 0.6)
	var t: Tween = h.mapa.create_tween().set_parallel()
	for p in gente:
		t.tween_property(p, "position", p.get_meta("destino"), randf_range(1.2, 1.8)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	await t.finished
	await decir("fortaleza_levantan_vista")
	h._aplaudir(gente)
	await _segun_kael("celebracion_fortaleza")
	Juego.bonus_ataque += 0.10
	Juego.monedas += 200
	Juego.dar_objeto("cura_50", 3)
	Juego.dar_objeto("potenciador_70", 1)
	Juego.dar_objeto("pase_valera", 1)
	Juego.dormir()
	Sonido.efecto("objeto")
	await decir("celebracion_fortaleza_fuerzas")
	h._parar_aplausos()
	await h.mapa.hud.fundido(true, 0.6)
	for p in gente:
		p.queue_free()
	for v in ocultos:
		v.visible = true
	h.mapa.refrescar()
	Juego.lugar_descanso = { "mapa": h.FORTALEZA, "entrada": "Enfermeria" }
	await h.mapa.hud.fundido(false, 0.6)
	await _segun_kael("fortaleza_libre")
	h.poner_mision(mision_despues())


## El ascensor de carga hacia Cúspide (cerrado hasta vencer a Valera).
func _ascensor() -> void:
	if not Juego.flag("fortaleza_liberada"):
		await decir("ascensor_cerrado")
		return
	if h.has_method("subir_a_cuspide"):
		await h.subir_a_cuspide()
		return
	await decir("ascensor_proxima")
