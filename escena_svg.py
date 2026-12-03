import random

MENSAJES_CELULAR = [
    {"app": "WhatsApp", "remitente": "Batsy Mecanico", "texto": "Tengo casa sola, vienes❤️?"},
    {"app": "Instagram", "remitente": "@Robetshyy67", "texto": "Estoy bien voladote"},
    {"app": "Mensaje SMS", "remitente": "Banco", "texto": "Consumo aprobado por $12.50 USD"},
    {"app": "WhatsApp", "remitente": "Grupo Proyectados", "texto": "Amoooooor es tan corto el cariño..."},
    {"app": "Alerta Sistema", "remitente": "Batería", "texto": "Queda 67% de batería restante"}
]


def obtener_notificacion_aleatoria():
    """Selecciona un mensaje aleatorio del diccionario de distractores móviles."""
    return random.choice(MENSAJES_CELULAR)


def _compactar_html(codigo_multilinea):
    """Elimina líneas vacías y sangrías para evitar conflictos con Markdown."""
    return " ".join(linea.strip() for linea in codigo_multilinea.splitlines() if linea.strip())


def _dibujar_conejo(cx=400, cy=225):
    """Genera las primitivas SVG de un conejo en medio de la carretera."""
    return f"""
    <ellipse cx="{cx}" cy="{cy + 26}" rx="28" ry="7" fill="rgba(0,0,0,0.45)" />
    <ellipse cx="{cx - 9}" cy="{cy - 34}" rx="5" ry="18" transform="rotate(-10 {cx - 9} {cy - 34})" fill="#F3F4F6" stroke="#374151" stroke-width="1.5"/>
    <ellipse cx="{cx + 9}" cy="{cy - 34}" rx="5" ry="18" transform="rotate(10 {cx + 9} {cy - 34})" fill="#F3F4F6" stroke="#374151" stroke-width="1.5"/>
    <ellipse cx="{cx - 9}" cy="{cy - 34}" rx="2.5" ry="12" transform="rotate(-10 {cx - 9} {cy - 34})" fill="#FCA5A5"/>
    <ellipse cx="{cx + 9}" cy="{cy - 34}" rx="2.5" ry="12" transform="rotate(10 {cx + 9} {cy - 34})" fill="#FCA5A5"/>
    <ellipse cx="{cx}" cy="{cy + 8}" rx="20" ry="17" fill="#E5E7EB" stroke="#374151" stroke-width="1.5"/>
    <circle cx="{cx}" cy="{cy - 12}" r="14" fill="#F9FAFB" stroke="#374151" stroke-width="1.5"/>
    <circle cx="{cx - 5}" cy="{cy - 14}" r="2.3" fill="#111827"/>
    <circle cx="{cx + 5}" cy="{cy - 14}" r="2.3" fill="#111827"/>
    <polygon points="{cx - 3},{cy - 8} {cx + 3},{cy - 8} {cx},{cy - 5}" fill="#F472B6"/>
    <ellipse cx="{cx - 11}" cy="{cy + 23}" rx="7" ry="4" fill="#F9FAFB" stroke="#374151" stroke-width="1.2"/>
    <ellipse cx="{cx + 11}" cy="{cy + 23}" rx="7" ry="4" fill="#F9FAFB" stroke="#374151" stroke-width="1.2"/>
    """


def _dibujar_semaforo_verde(x=535, y=105):
    """Genera un semáforo en luz verde al costado derecho de la vía (estímulo No-Go)."""
    return f"""
    <rect x="{x + 14}" y="{y + 68}" width="6" height="52" fill="#374151"/>
    <rect x="{x}" y="{y}" width="34" height="72" rx="6" fill="#1F2937" stroke="#9CA3AF" stroke-width="1.5"/>
    <circle cx="{x + 17}" cy="{y + 15}" r="7" fill="#450A0A"/>
    <circle cx="{x + 17}" cy="{y + 36}" r="7" fill="#422006"/>
    <circle cx="{x + 17}" cy="{y + 57}" r="8" fill="#10B981" stroke="#A7F3D0" stroke-width="2"/>
    """


def _dibujar_notificacion_celular(mensaje_dict):
    """Dibuja una ventana emergente estilo smartphone en la esquina superior izquierda."""
    app = mensaje_dict["app"]
    remitente = mensaje_dict["remitente"]
    texto = mensaje_dict["texto"]

    return f"""
    <g>
        <rect x="20" y="18" width="275" height="74" rx="12" fill="rgba(17, 24, 39, 0.94)" stroke="#38BDF8" stroke-width="2"/>
        <circle cx="44" cy="42" r="11" fill="#0284C7"/>
        <text x="44" y="46" font-family="sans-serif" font-size="12" font-weight="bold" fill="white" text-anchor="middle"></text>
        <text x="64" y="37" font-family="sans-serif" font-size="11" font-weight="bold" fill="#38BDF8">{app.upper()} • AHORA</text>
        <text x="64" y="54" font-family="sans-serif" font-size="13" font-weight="bold" fill="#F9FAFB">{remitente}</text>
        <text x="64" y="73" font-family="sans-serif" font-size="12" fill="#D1D5DB">{texto}</text>
    </g>
    """


def _dibujar_cabina_auto(velocidad_kmh, clima):
    """Dibuja el capó del vehículo, el volante y el velocímetro HUD."""
    return f"""
    <polygon points="150,360 240,305 560,305 650,360" fill="#1E293B" stroke="#475569" stroke-width="2"/>
    <line x1="400" y1="305" x2="400" y2="360" stroke="#334155" stroke-width="2"/>
    <path d="M 290 360 A 110 85 0 0 1 510 360" fill="none" stroke="#0F172A" stroke-width="14"/>
    <path d="M 290 360 A 110 85 0 0 1 510 360" fill="none" stroke="#64748B" stroke-width="2"/>
    <rect x="335" y="318" width="130" height="36" rx="6" fill="#090D16" stroke="#38BDF8" stroke-width="1.5"/>
    <text x="400" y="335" font-family="monospace" font-size="14" font-weight="bold" fill="#38BDF8" text-anchor="middle">{velocidad_kmh} km/h</text>
    <text x="400" y="349" font-family="sans-serif" font-size="10" fill="#94A3B8" text-anchor="middle">{clima}</text>
    """


def generar_escena_svg(
    estado="boxes",
    tipo_estimulo="ninguno",
    con_notificacion=False,
    mensaje_celular=None,
    velocidad_kmh=80,
    clima="Asfalto Seco",
    resultado_tramo=None
):
    """
    Construye el código SVG de 800x360 px. En el estado 'estimulo' el conejo
    o semáforo aparece de improviso sin banner textual ni cambio de borde.
    """
    if "Mojada" in clima:
        color_cielo = "#334155"
        color_suelo = "#1E3A2F"
        color_asfalto = "#1F2937"
    else:
        color_cielo = "#0EA5E9"
        color_suelo = "#15803D"
        color_asfalto = "#374151"

    capa_entorno = f"""
    <rect x="0" y="0" width="800" height="150" fill="{color_cielo}"/>
    <rect x="0" y="150" width="800" height="210" fill="{color_suelo}"/>
    <polygon points="365,150 435,150 680,360 120,360" fill="{color_asfalto}" stroke="#E5E7EB" stroke-width="3"/>
    <line x1="400" y1="155" x2="400" y2="180" stroke="#FACC15" stroke-width="3"/>
    <line x1="400" y1="195" x2="400" y2="235" stroke="#FACC15" stroke-width="4"/>
    <line x1="400" y1="255" x2="400" y2="305" stroke="#FACC15" stroke-width="5"/>
    """

    capa_estimulos = ""
    borde_alerta = "#475569"
    banner_superior = ""

    if estado == "boxes":
        banner_superior = """
        <rect x="210" y="18" width="380" height="36" rx="8" fill="rgba(15, 23, 42, 0.85)"/>
        <text x="400" y="41" font-family="sans-serif" font-size="15" font-weight="bold" fill="#F8FAFC" text-anchor="middle">SISTEMA LISTO — Presiona Iniciar Prueba</text>
        """
    elif estado == "conduciendo":
        pass  # Carretera limpia sin avisos previos
    elif estado == "estimulo":
        # Aparición pura del estímulo sin banner ni cambio de color en el borde
        if tipo_estimulo == "conejo":
            capa_estimulos += _dibujar_conejo(cx=400, cy=225)
        elif tipo_estimulo == "semaforo_verde":
            capa_estimulos += _dibujar_semaforo_verde(x=535, y=105)

    elif estado == "feedback" and resultado_tramo is not None:
        if resultado_tramo["tipo"] == "conejo":
            if resultado_tramo["colision"]:
                borde_alerta = "#DC2626"
                capa_estimulos += '<line x1="355" y1="305" x2="382" y2="230" stroke="#111827" stroke-width="6"/>'
                capa_estimulos += '<line x1="445" y1="305" x2="418" y2="230" stroke="#111827" stroke-width="6"/>'
                capa_estimulos += _dibujar_conejo(cx=400, cy=225)
                msg = f"IMPACTO — Faltaron {abs(resultado_tramo['margen'])} m para detenerte"
                color_ban = "#B91C1C"
            else:
                borde_alerta = "#16A34A"
                capa_estimulos += '<line x1="355" y1="305" x2="372" y2="262" stroke="#111827" stroke-width="6"/>'
                capa_estimulos += '<line x1="445" y1="305" x2="428" y2="262" stroke="#111827" stroke-width="6"/>'
                capa_estimulos += _dibujar_conejo(cx=400, cy=225)
                msg = f"¡CONEJO A SALVO! Te detuviste {resultado_tramo['margen']} m antes"
                color_ban = "#15803D"
        else:
            capa_estimulos += _dibujar_semaforo_verde(x=535, y=105)
            if resultado_tramo["acierto_inhibicion"]:
                borde_alerta = "#16A34A"
                msg = "EXCELENTE CONTROL — Respetaste la vía libre sin frenar"
                color_ban = "#15803D"
            else:
                borde_alerta = "#D97706"
                msg = "FRENADO INNECESARIO — Era luz verde (Error de comisión)"
                color_ban = "#B45309"

        banner_superior = f"""
        <rect x="150" y="15" width="500" height="38" rx="8" fill="{color_ban}"/>
        <text x="400" y="39" font-family="sans-serif" font-size="14" font-weight="bold" fill="white" text-anchor="middle">{msg}</text>
        """

    capa_cabina = _dibujar_cabina_auto(velocidad_kmh, clima)

    capa_celular = ""
    if con_notificacion and estado in ["conduciendo", "estimulo"]:
        msg_obj = mensaje_celular if mensaje_celular else obtener_notificacion_aleatoria()
        capa_celular = _dibujar_notificacion_celular(msg_obj)

    svg_crudo = f"""
    <div style="display: flex; justify-content: center; margin-bottom: 12px;">
        <svg width="100%" height="100%" viewBox="0 0 800 360" style="max-width: 820px; border-radius: 12px; border: 4px solid {borde_alerta}; box-shadow: 0 8px 20px rgba(0,0,0,0.25);">
            {capa_entorno}
            {capa_estimulos}
            {capa_cabina}
            {capa_celular}
            {banner_superior}
        </svg>
    </div>
    """
    return _compactar_html(svg_crudo)


def generar_podio_html(df_ordenado):
    """
    Construye un podio visual olímpico (2.º Plata, 1.º Oro, 3.º Bronce)
    a partir de los tres primeros registros del ranking ordenado.
    """
    top = df_ordenado.head(3).to_dict(orient="records")

    p1_nom = top[0]["Piloto"] if len(top) >= 1 else "---"
    p1_tr = f"{top[0]['TR Promedio (ms)']} ms" if len(top) >= 1 else "-"

    p2_nom = top[1]["Piloto"] if len(top) >= 2 else "---"
    p2_tr = f"{top[1]['TR Promedio (ms)']} ms" if len(top) >= 2 else "-"

    p3_nom = top[2]["Piloto"] if len(top) >= 3 else "---"
    p3_tr = f"{top[2]['TR Promedio (ms)']} ms" if len(top) >= 3 else "-"

    html_podio = f"""
    <div style="display: flex; justify-content: center; align-items: flex-end; gap: 14px; margin: 20px 0 28px 0; font-family: sans-serif;">
        <div style="width: 175px; text-align: center;">
            <div style="color: #E2E8F0; font-weight: bold; font-size: 15px; margin-bottom: 4px;">🥈 {p2_nom}</div>
            <div style="color: #94A3B8; font-size: 13px; margin-bottom: 6px;">{p2_tr}</div>
            <div style="height: 85px; background: linear-gradient(180deg, #94A3B8, #475569); border-radius: 10px 10px 0 0; display: flex; align-items: center; justify-content: center; color: white; font-size: 26px; font-weight: bold; border-top: 3px solid #E2E8F0;">2°</div>
        </div>
        <div style="width: 195px; text-align: center;">
            <div style="color: #FDE047; font-weight: bold; font-size: 17px; margin-bottom: 4px;">🥇 {p1_nom}</div>
            <div style="color: #FEF08A; font-size: 14px; margin-bottom: 6px;">{p1_tr}</div>
            <div style="height: 120px; background: linear-gradient(180deg, #F59E0B, #B45309); border-radius: 10px 10px 0 0; display: flex; align-items: center; justify-content: center; color: white; font-size: 32px; font-weight: bold; border-top: 3px solid #FEF08A; box-shadow: 0 0 18px rgba(245, 158, 11, 0.4);">1°</div>
        </div>
        <div style="width: 175px; text-align: center;">
            <div style="color: #FDBA74; font-weight: bold; font-size: 15px; margin-bottom: 4px;">🥉 {p3_nom}</div>
            <div style="color: #94A3B8; font-size: 13px; margin-bottom: 6px;">{p3_tr}</div>
            <div style="height: 65px; background: linear-gradient(180deg, #D97706, #78350F); border-radius: 10px 10px 0 0; display: flex; align-items: center; justify-content: center; color: white; font-size: 24px; font-weight: bold; border-top: 3px solid #FDBA74;">3°</div>
        </div>
    </div>
    """
    return _compactar_html(html_podio)