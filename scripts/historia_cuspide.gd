extends RefCounted
## CIUDAD 6: Cúspide y la Aguja del Alba (Marcus, El Benefactor). El clímax del juego.
## Lo llama scripts/historia.gd (al entrar a estos mapas, en sus eventos y después de sus combates).
## Los TEXTOS están en datos/dialogos.json.
##
## Cúspide (arriba del ascensor de carga de la Fortaleza):
##   - La utopía que Marcus les robó a Darg y Eve: cielo azul de verdad, mármol, oro y agua pura.
##     Los ciudadanos (la élite) viven felices y miran a Pan con asco: "un salvaje ensuciando el mármol".
##   - La fuente de la plaza es el lugar para descansar. La Boutique del Alba vende Curas 80%.
##   - Misión "El jardín de Eve": Olmo, el viejo jardinero que trabajó con tus padres, te pide la caja
##     de semillas de Eve (rincón sureste del jardín). Te da Curas 80% y te cuenta el secreto del Heraldo.
##   - Dos Guardias del Alba cuidan la Aguja. La puerta se abre con los Códigos de la Capital de Kael
##     (o por el pasaje de servicio que conoce Olmo).
## La Aguja del Alba: Marcus te recibe sonriendo y te ofrece ser su heredero. Pelea final (ver combate.gd:
##   Manipulación Genética, humo del Lobo, el Candado de la Gárgola, el vapor del Demonio y el Heraldo).
##   Al ganar: Marcus de rodillas, su último discurso, el golpe final (pantalla en blanco) y el final
##   según lo que hiciste con Kael (escenas/final.tscn). Después de los créditos: el post-juego.

const NIVELES_MARCUS := [7, 7, 7, 8]   # Lobo, Gárgola, Demonio, Heraldo (el GDD dice 10, 10, máx, máx; ver README)
const ESCENA_FINAL := "res://escenas/final.tscn"

var h: Node   # el autoload Historia


func _init(historia: Node) -> void:
	h = historia


func decir(id) -> void:
	await h.decir(id)


func _libre(id: String) -> void:
	await h._decir_libre(id, "juego_terminado")


## Dice "<id>_perdon" o "<id>_ejecutado" si existe (según lo que Pan hizo con Kael); si no, "<id>".
func _segun_kael(id: String) -> void:
	for sufijo in [["kael_perdonado", "_perdon"], ["kael_ejecutado", "_ejecutado"]]:
		if Juego.flag(sufijo[0]) and Juego.dialogos.has(id + sufijo[1]):
			await decir(id + sufijo[1])
			return
	await decir(id)


func mision_aguja() -> String:
	return "Sube a la Aguja del Alba (norte de Cúspide). Marcus te espera."


## Lo llama la Fortaleza de Hierro cuando Pan usa el ascensor de carga.
func subir() -> void:
	if not Juego.flag("cuspide_visitada"):
		await decir("ascensor_subir")
	await h.mapa.hud.fundido(true, 0.8)
	Juego.ir_a_mapa(h.CUSPIDE, "Ascensor")


# ---------------------------------------------------------------------------
# Al entrar a los mapas
# ---------------------------------------------------------------------------

func al_entrar_mapa(nombre: String) -> void:
	match nombre:
		"cuspide":
			if not Juego.flag("cuspide_visitada"):
				await _llegada()
			elif Juego.flag("juego_terminado") and not Juego.flag("postjuego_visto"):
				await _postjuego()
		"aguja_del_alba":
			if not Juego.flag("aguja_visitada"):
				Juego.flags["aguja_visitada"] = true
				await decir("aguja_llegada")


func _llegada() -> void:
	Juego.flags["cuspide_visitada"] = true
	Juego.lugar_descanso = { "mapa": h.CUSPIDE, "entrada": "Fuente" }
	await h.mostrar_imagen("cuspide_llegada", "cuspide_llegada")
	await h.mapa.pan.caminar_a(h._px(27.5, 36))
	var elite: Node2D = h._nodo("Elite4")
	if elite:
		h.mapa.pan.mirar_a(elite.position)
	await decir("cuspide_desprecio")
	h.poner_mision(mision_aguja())
	Juego.guardar_pronto = true


# ---------------------------------------------------------------------------
# Eventos. Devuelve false si el evento no es de esta ciudad.
# ---------------------------------------------------------------------------

func ejecutar(evento: String, nodo: Node) -> bool:
	match evento:
		# --- Cúspide ---
		"ascensor_cuspide":
			await _ascensor()
		"fuente_cuspide":
			await _fuente()
		"tienda_cuspide":
			if not Juego.flag("hablo_tendero"):
				Juego.flags["hablo_tendero"] = true
				await _libre("tendero_cuspide")
			await h.mapa.hud.abrir_tienda("Boutique del Alba", load("res://scripts/tienda_ui.gd").SURTIDO_CUSPIDE)
		"elite_1", "elite_2", "elite_3", "elite_4", "nino_cuspide", "sirviente":
			if Juego.flag("juego_terminado"):
				await _segun_kael(evento + "_libre")
			else:
				await _segun_kael(evento)
		"inv_placa_fundadores", "inv_altavoz_dorado", "inv_invernadero_eve", "inv_mirador":
			await _libre(evento)
		"olmo":
			await _olmo()
		"semillas_eve":
			await _semillas()
		"guardia_alba_1", "guardia_alba_2":
			await _guardia(evento)
		"paso_aguja":
			if not Juego.flag("guardia_alba_1_derrotado"):
				await _guardia("guardia_alba_1", true)
			elif not Juego.flag("guardia_alba_2_derrotado"):
				await _guardia("guardia_alba_2", true)
		"puerta_aguja":
			await _puerta_aguja()

		# --- La Aguja del Alba ---
		"salida_aguja":
			await h.mapa.hud.fundido(true, 0.4)
			Juego.ir_a_mapa(h.CUSPIDE, "Aguja")
		"encuentro_marcus", "marcus":
			if not Juego.flag("marcus_derrotado"):
				await _marcus(evento == "encuentro_marcus")
		"inv_trono":
			await _libre("inv_trono")
		_:
			return false
	return true


func despues_de_combate(evento: String, resultado: String) -> bool:
	match evento:
		"guardia_alba_1", "guardia_alba_2":
			if resultado == "victoria":
				Juego.flags[evento + "_derrotado"] = true
				h.mapa.refrescar()
				await decir(evento + "_derrotado")
				if Juego.flag("guardia_alba_1_derrotado") and Juego.flag("guardia_alba_2_derrotado"):
					await decir("guardias_alba_vencidos")
		"marcus":
			if resultado == "victoria":
				await _climax()
			else:
				await decir("marcus_gana")
		_:
			return false
	return true


# ---------------------------------------------------------------------------
# Cúspide
# ---------------------------------------------------------------------------

func _ascensor() -> void:
	var opcion: int = await h.mapa.hud.elegir("¿Bajar a la Fortaleza de Hierro?", ["Bajar", "Quedarme"])
	if opcion != 0:
		return
	await h.mapa.hud.fundido(true, 0.6)
	Juego.ir_a_mapa(h.FORTALEZA, "Ascensor")


## La fuente de agua pura: aquí descansan las cartas (es el "hotel" de Cúspide, gratis).
func _fuente() -> void:
	Juego.lugar_descanso = { "mapa": h.CUSPIDE, "entrada": "Fuente" }
	if not Juego.flag("bebio_fuente"):
		Juego.flags["bebio_fuente"] = true
		await decir("fuente_primera")
	await h._dormir("fuente_cuspide_libre" if Juego.flag("juego_terminado") else "fuente_cuspide")


## Olmo, el jardinero que trabajó con Darg y Eve. Misión: la caja de semillas de Eve.
func _olmo() -> void:
	if Juego.flag("juego_terminado"):
		await _segun_kael("olmo_libre")
		return
	if Juego.mision_completa("semillas_eve"):
		await decir("olmo_despues")
		return
	if not Juego.mision_activa("semillas_eve"):
		Juego.flags["hablo_olmo"] = true
		await decir("olmo_pide")
		Juego.flags["mision_olmo"] = true
		Juego.empezar_mision("semillas_eve", "El jardín de Eve: busca la caja de semillas de tu madre (rincón sureste del jardín) y llévasela a Olmo.")
		h.mapa.refrescar()
		h.mapa.hud.mostrar_aviso("Nueva misión: El jardín de Eve")
		return
	if not Juego.flag("semillas_encontradas"):
		await decir("olmo_espera")
		return
	Juego.completar_mision("semillas_eve")
	await decir("olmo_gracias")
	Juego.dar_objeto("cura_80", 2)
	Juego.dar_objeto("potenciador_70", 1)
	Sonido.efecto("objeto")
	await decir([{ "quien": "", "texto": "Olmo te dio 2 Curas 80% y un Potenciador 70%." }])
	await decir("olmo_heraldo")


func _semillas() -> void:
	if Juego.flag("semillas_encontradas"):
		return
	Juego.flags["semillas_encontradas"] = true
	Juego.dar_objeto("semillas_eve", 1)
	h.mapa.refrescar()
	Sonido.efecto("objeto")
	await decir("semillas_encontradas")


func _guardia(evento: String, al_pasar := false) -> void:
	if Juego.flag(evento + "_derrotado"):
		return
	Sonido.efecto("alerta")
	var guardia: Node2D = h._nodo("GuardiaAlba1" if evento == "guardia_alba_1" else "GuardiaAlba2")
	if guardia:
		h.mapa.pan.mirar_a(guardia.position)
	if al_pasar:
		await decir("paso_aguja")
	await decir(evento)
	if not Juego.hay_cartas_vivas():
		await decir("sin_cartas_pelea")
		await h.mapa.retroceder_pan(Vector2.DOWN, 18.0)
		return
	var datos := {
		"tipo": "entrenador",
		"evento": evento,
		"fondo": "cuspide",
		"musica": "jefe",
		"tactico": true,
		"curas": 1,
		"potenciadores": 1,
		"botin": { "monedas": 220, "reliquias": 5 },
	}
	if evento == "guardia_alba_1":
		datos["entrenador"] = { "nombre": "Centinela Áureo", "sprite": "res://arte/personajes/guardia_alba_combate.png" }
		datos["equipo"] = [{ "id": "caballero_de_neon", "nivel": 7 }, { "id": "eco_cristalino", "nivel": 6 }, { "id": "bailarina_electrica", "nivel": 6 }]
		datos["frases"] = { "inicio": "Limpia tus botas antes de morir, salvaje.", "golpe": "Brillante.", "derrota": "El Benefactor... se enterará de esto." }
	else:
		datos["entrenador"] = { "nombre": "Centinela Solar", "sprite": "res://arte/personajes/guardia_alba_combate.png" }
		datos["equipo"] = [{ "id": "vigilante_ciego", "nivel": 7 }, { "id": "demonio_de_vapor", "nivel": 6 }, { "id": "eco_cristalino", "nivel": 7 }]
		datos["frases"] = { "inicio": "Nadie sube a la Aguja sin invitación.", "golpe": "Así se pelea en el cielo.", "derrota": "Pasa. Él ya te está esperando." }
	await h.mapa.iniciar_combate(datos)


func _puerta_aguja() -> void:
	if Juego.flag("juego_terminado") or Juego.flag("aguja_abierta"):
		await h.mapa.hud.fundido(true, 0.4)
		Juego.ir_a_mapa(h.AGUJA, "Sur")
		return
	if not Juego.flag("guardia_alba_1_derrotado"):
		await _guardia("guardia_alba_1", true)
		return
	if not Juego.flag("guardia_alba_2_derrotado"):
		await _guardia("guardia_alba_2", true)
		return
	if Juego.tiene_objeto("codigos_capital"):
		await decir("puerta_codigos")
	elif Juego.flag("hablo_olmo"):
		await decir("puerta_pasaje_olmo")
	else:
		await decir("puerta_cerrada")
		h.poner_mision("La puerta de la Aguja está sellada. Quizás alguien de Cúspide conozca otra entrada (el jardinero del jardín, al sureste).")
		return
	Sonido.efecto("puerta", 0.6)
	Juego.flags["aguja_abierta"] = true
	h.mapa.refrescar()
	h.poner_mision("Entra a la Aguja del Alba. Marcus te espera en la sala del trono.")
	await h.mapa.hud.fundido(true, 0.5)
	Juego.ir_a_mapa(h.AGUJA, "Sur")


# ---------------------------------------------------------------------------
# Marcus
# ---------------------------------------------------------------------------

func _marcus(al_pasar: bool) -> void:
	var marcus: Node2D = h._nodo("Marcus")
	if marcus:
		h.mapa.pan.mirar_a(marcus.position)
	if not Juego.flag("marcus_hablo"):
		Juego.flags["marcus_hablo"] = true
		Sonido.musica("")
		if al_pasar:
			await h.mapa.pan.caminar_a(h._px(14.5, 10))
		await _segun_kael("marcus_bienvenida")
		await decir("marcus_oferta")
		var opcion: int = await h.mapa.hud.elegir("¿Qué le respondes a Marcus?", ["Nunca.", "(Silencio)", "¿Por qué los mataste?"])
		await decir(["marcus_resp_nunca", "marcus_resp_silencio", "marcus_resp_porque"][clampi(opcion, 0, 2)])
		await _segun_kael("marcus_pelea")
	else:
		if al_pasar and Juego.flag("marcus_rechazado_hoy"):
			return
		await decir("marcus_otra")
	if not Juego.hay_cartas_vivas():
		await decir("sin_cartas_pelea")
		await h.mapa.retroceder_pan(Vector2.DOWN, 24.0)
		return
	await pelear_con_marcus()


func pelear_con_marcus() -> void:
	await h.mapa.iniciar_combate({
		"tipo": "entrenador",
		"evento": "marcus",
		"fondo": "trono",
		"musica": "marcus",
		"comandante": true,
		"tactico": true,
		"benefactor": true,
		"entrenador": { "nombre": "Marcus", "sprite": "res://arte/personajes/marcus_combate.png" },
		"equipo": [
			{ "id": "lobo_de_ceniza", "nivel": NIVELES_MARCUS[0], "humo_total": true },
			{ "id": "gargola_de_asfalto", "nivel": NIVELES_MARCUS[1] },
			{ "id": "demonio_de_vapor", "nivel": NIVELES_MARCUS[2] },
			{ "id": "heraldo_del_alba", "nivel": NIVELES_MARCUS[3] },
		],
		"frases": {
			"inicio": "Te ofrecí un trono. Elegiste el barro.",
			"golpe": "¿Eso es todo lo que te enseñaron Darg y Eve?",
			"pierde": "Reemplazable.",
			"ultima": ["Contempla la perfección.", "El Heraldo del Alba. El sueño de tus padres... en mis manos."],
			"manipulacion": "Las reglas son para los que no las escriben.",
			"derrota": "...Imposible.",
		},
	})


## La caída de Marcus: de rodillas, su último discurso, el golpe final y el final del juego.
func _climax() -> void:
	Juego.flags["marcus_derrotado"] = true
	Juego.flags["marcus_rodillas"] = true
	Sonido.musica("")
	Sonido.ambiente("")
	h.mapa.refrescar()
	h.mapa.pan.global_position = h._px(14.5, 10)
	h.mapa.pan.mirar_a(h._px(14.5, 7))
	h.mapa.pan.get_node("Camara").reset_smoothing()
	await decir("climax_sala")
	await h.mostrar_imagen("climax_marcus", "marcus_ultimas_palabras")
	await _segun_kael("pan_responde")
	await decir("golpe_final")
	# La pantalla se funde a blanco (no se ve violencia)
	var t: Tween = h.mapa.create_tween()
	h.mapa.hud.transicion.color = Color(1, 1, 1, 0)
	t.tween_property(h.mapa.hud.transicion, "color:a", 1.0, 1.2)
	await t.finished
	Sonido.efecto("golpe_fuerte", 0.5, 2.0)
	await h.mapa.get_tree().create_timer(1.2).timeout
	Juego.flags["marcus_rodillas"] = false
	Juego.flags["final_b"] = Juego.flag("kael_ejecutado")   # Final A si perdonaste a Kael; B si lo ejecutaste
	Juego.cambiar_escena(ESCENA_FINAL)


## Después de los créditos: Pan vuelve a Cúspide y puede seguir jugando (atrapar las 24 criaturas).
func _postjuego() -> void:
	Juego.flags["postjuego_visto"] = true
	await _segun_kael("postjuego_bienvenida")
	h.poner_mision(mision_coleccion())
	Juego.guardar_pronto = true


func mision_coleccion() -> String:
	var n := Juego.especies_atrapadas()
	var total := Juego.criaturas.size()
	if n >= total:
		return "¡Completaste la colección: las %d criaturas! Gracias por jugar." % total
	return "Post-juego: completa tu colección (%d de %d criaturas). En el mirador del noreste de Cúspide anidan las bestias de Marcus." % [n, total]
