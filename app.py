import os
import time
import random
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import holoviews as hv
import hvplot.pandas  # noqa: F401
from bokeh.embed import file_html
from bokeh.resources import INLINE

from motor_fisico import (
    COEFICIENTES_FRICCION,
    calcular_distancia_obstaculo_calibrada,
    calcular_distancias_frenado,
    calcular_estadisticas_muestrales,
    evaluar_costo_distraccion,
    clasificar_aptitud_vial
)
from escena_svg import (
    obtener_notificacion_aleatoria,
    generar_escena_svg,
    generar_podio_html
)

hv.extension("bokeh")

ARCHIVO_RANKING = "ranking_neurodrive.csv"
TOTAL_TRAMOS = 6


def generar_secuencia_tramos():
    """Crea una secuencia balanceada de 6 tramos y la mezcla aleatoriamente."""
    tramos = [
        {"tipo": "conejo", "celular": False},
        {"tipo": "conejo", "celular": False},
        {"tipo": "conejo", "celular": True},
        {"tipo": "conejo", "celular": True},
        {"tipo": "semaforo_verde", "celular": False},
        {"tipo": "semaforo_verde", "celular": False}
    ]
    random.shuffle(tramos)
    return tramos


def inicializar_sesion():
    """Inicializa todas las variables persistentes en st.session_state."""
    if "estado" not in st.session_state:
        st.session_state.estado = "boxes"
        st.session_state.tramo_actual = 0
        st.session_state.secuencia_tramos = generar_secuencia_tramos()
        st.session_state.t_inicio_estimulo = 0.0
        st.session_state.mensaje_celular_actual = None
        st.session_state.resultado_ultimo_tramo = None
        st.session_state.tiempos_atento = []
        st.session_state.tiempos_distraido = []
        st.session_state.historial_tramos = []
        st.session_state.aciertos_nogo = 0
        st.session_state.total_nogo = 0
        st.session_state.guardado_en_csv = False


def reiniciar_prueba():
    """Restablece los contadores para iniciar una nueva sesión de conducción."""
    st.session_state.estado = "boxes"
    st.session_state.tramo_actual = 0
    st.session_state.secuencia_tramos = generar_secuencia_tramos()
    st.session_state.t_inicio_estimulo = 0.0
    st.session_state.mensaje_celular_actual = None
    st.session_state.resultado_ultimo_tramo = None
    st.session_state.tiempos_atento = []
    st.session_state.tiempos_distraido = []
    st.session_state.historial_tramos = []
    st.session_state.aciertos_nogo = 0
    st.session_state.total_nogo = 0
    st.session_state.guardado_en_csv = False


def guardar_resultado_ranking(piloto, velocidad_kmh, clima, media_ms, inhibicion_pct, delta_m):
    """Agrega el resumen de la partida al archivo CSV local para el podio y ranking."""
    nuevo_registro = pd.DataFrame([{
        "Piloto": piloto if piloto.strip() else "Anónimo",
        "Velocidad (km/h)": velocidad_kmh,
        "Calzada": clima,
        "TR Promedio (ms)": media_ms,
        "Control Inhibitorio (%)": inhibicion_pct,
        "Metros Extra Celular (m)": delta_m
    }])

    if os.path.exists(ARCHIVO_RANKING):
        df_existente = pd.read_csv(ARCHIVO_RANKING)
        df_actualizado = pd.concat([df_existente, nuevo_registro], ignore_index=True)
    else:
        df_actualizado = nuevo_registro

    df_actualizado.to_csv(ARCHIVO_RANKING, index=False)


def mostrar_grafico_hvplot(objeto_hv, altura=370):
    """Convierte un objeto hvPlot a HTML autónomo de Bokeh y lo incrusta en Streamlit."""
    figura_bokeh = hv.render(objeto_hv, backend="bokeh")
    html_grafico = file_html(figura_bokeh, INLINE, "Telemetria NeuroDrive")
    components.html(html_grafico, height=altura)


def main():
    st.set_page_config(page_title="NeuroDrive | Simulador Vial", page_icon="🏎️", layout="centered")
    inicializar_sesion()

    with st.sidebar:
        st.header(" Parámetros del Vehículo")
        nombre_piloto = st.text_input("Nombre del Piloto:", value="Piloto 1")
        velocidad_kmh = st.slider("Velocidad de Crucero (km/h):", min_value=40, max_value=120, value=80, step=10)
        clima_seleccionado = st.selectbox("Estado de la Calzada:", list(COEFICIENTES_FRICCION.keys()))
        mu_actual = COEFICIENTES_FRICCION[clima_seleccionado]
        distancia_obstaculo = calcular_distancia_obstaculo_calibrada(velocidad_kmh, mu_actual)

        st.markdown("---")
        st.markdown(f"**Coeficiente de fricción ($\mu$):** `{mu_actual}`")
        st.markdown(f"**Distancia calibrada del conejo:** `{distancia_obstaculo} m`")

        if st.button(" Reiniciar Simulador", use_container_width=True):
            reiniciar_prueba()
            st.rerun()

    st.title(" NeuroDrive: Telemetría de Frenado y Atención Dividida")
    st.caption("Simulador cinemático y cognitivo bajo el paradigma experimental Go / No-Go")

    progreso = st.session_state.tramo_actual / TOTAL_TRAMOS
    st.progress(progreso, text=f"Progreso de la prueba: Tramo {st.session_state.tramo_actual} de {TOTAL_TRAMOS}")

    estado = st.session_state.estado

    
    # ESTADO q0: EN BOXES
    
    if estado == "boxes":
        svg = generar_escena_svg(
            estado="boxes",
            velocidad_kmh=velocidad_kmh,
            clima=clima_seleccionado
        )
        st.markdown(svg, unsafe_allow_html=True)

        st.info(
            "**Controles de Teclado:** Mantén tus dedos listos. Si aparece un **conejo en la carretera** "
            "(sin aviso previo), presiona la tecla **Espacio** para frenar. Si aparece un **semáforo en verde**, "
            "presiona **Flecha abajo (↓)** para mantener la marcha."
        )

        if st.button(" INICIAR PRUEBA DE CONDUCCIÓN", type="primary", use_container_width=True):
            st.session_state.estado = "conduciendo"
            st.rerun()

    
    # ESTADO q1: CONDUCIENDO (ESPERA ALEATORIA)
    
    elif estado == "conduciendo":
        tramo_info = st.session_state.secuencia_tramos[st.session_state.tramo_actual]
        if tramo_info["celular"]:
            st.session_state.mensaje_celular_actual = obtener_notificacion_aleatoria()
        else:
            st.session_state.mensaje_celular_actual = None

        svg = generar_escena_svg(
            estado="conduciendo",
            con_notificacion=tramo_info["celular"],
            mensaje_celular=st.session_state.mensaje_celular_actual,
            velocidad_kmh=velocidad_kmh,
            clima=clima_seleccionado
        )
        st.markdown(svg, unsafe_allow_html=True)

        retardo = random.uniform(1.5, 3.8)
        time.sleep(retardo)

        st.session_state.t_inicio_estimulo = time.perf_counter()
        st.session_state.estado = "estimulo"
        st.rerun()

    
    # ESTADO q2: ESTÍMULO ACTIVO (APARICIÓN SORPRESA + TECLAS)
    
    elif estado == "estimulo":
        tramo_info = st.session_state.secuencia_tramos[st.session_state.tramo_actual]
        tipo = tramo_info["tipo"]
        con_cel = tramo_info["celular"]

        svg = generar_escena_svg(
            estado="estimulo",
            tipo_estimulo=tipo,
            con_notificacion=con_cel,
            mensaje_celular=st.session_state.mensaje_celular_actual,
            velocidad_kmh=velocidad_kmh,
            clima=clima_seleccionado
        )
        st.markdown(svg, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            clic_freno = st.button(
                " PISAR PEDAL DE FRENO [Espacio]",
                type="primary",
                use_container_width=True,
                shortcut="Space"
            )
        with col2:
            clic_seguir = st.button(
                " MANTENER MARCHA [Flecha ↓]",
                use_container_width=True,
                shortcut="Down"
            )

        if clic_freno or clic_seguir:
            t_reaccion = time.perf_counter() - st.session_state.t_inicio_estimulo
            num_tramo = st.session_state.tramo_actual + 1

            if tipo == "conejo":
                if clic_freno:
                    fisica = calcular_distancias_frenado(
                        velocidad_kmh, t_reaccion, mu_actual, distancia_obstaculo
                    )
                    if con_cel:
                        st.session_state.tiempos_distraido.append(t_reaccion)
                        condicion_txt = "Con Celular"
                    else:
                        st.session_state.tiempos_atento.append(t_reaccion)
                        condicion_txt = "Atento"

                    st.session_state.resultado_ultimo_tramo = {
                        "tipo": "conejo",
                        "colision": fisica["colision"],
                        "margen": fisica["margen"],
                        "tr_ms": round(t_reaccion * 1000, 1),
                        "d_reaccion": fisica["d_reaccion"],
                        "d_frenado": fisica["d_frenado"],
                        "d_total": fisica["d_total"]
                    }
                    st.session_state.historial_tramos.append({
                        "Tramo": f"Tramo {num_tramo}",
                        "Condición": condicion_txt,
                        "TR (ms)": round(t_reaccion * 1000, 1),
                        "Distancia Reacción (m)": fisica["d_reaccion"],
                        "Distancia Frenado (m)": fisica["d_frenado"],
                        "Distancia Total (m)": fisica["d_total"]
                    })
                else:
                    st.session_state.resultado_ultimo_tramo = {
                        "tipo": "conejo",
                        "colision": True,
                        "margen": -distancia_obstaculo,
                        "tr_ms": round(t_reaccion * 1000, 1),
                        "d_reaccion": distancia_obstaculo,
                        "d_frenado": 0.0,
                        "d_total": distancia_obstaculo
                    }

            elif tipo == "semaforo_verde":
                st.session_state.total_nogo += 1
                acierto = bool(clic_seguir and not clic_freno)
                if acierto:
                    st.session_state.aciertos_nogo += 1
                st.session_state.resultado_ultimo_tramo = {
                    "tipo": "semaforo_verde",
                    "acierto_inhibicion": acierto
                }

            st.session_state.tramo_actual += 1
            st.session_state.estado = "feedback"
            st.rerun()

    
    # ESTADO q3: FEEDBACK INMEDIATO DEL TRAMO
    
    elif estado == "feedback":
        res = st.session_state.resultado_ultimo_tramo
        svg = generar_escena_svg(
            estado="feedback",
            velocidad_kmh=velocidad_kmh,
            clima=clima_seleccionado,
            resultado_tramo=res
        )
        st.markdown(svg, unsafe_allow_html=True)

        if res["tipo"] == "conejo":
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Tiempo Reacción", f"{res['tr_ms']} ms")
            c2.metric("Dist. Reacción (MRU)", f"{res['d_reaccion']} m")
            c3.metric("Dist. Frenado (MRUV)", f"{res['d_frenado']} m")
            c4.metric(
                "Detención Total",
                f"{res['d_total']} m",
                delta=f"Meta < {distancia_obstaculo} m",
                delta_color="inverse"
            )

        if st.session_state.tramo_actual < TOTAL_TRAMOS:
            if st.button(" CONTINUAR AL SIGUIENTE TRAMO [Espacio]", type="primary", use_container_width=True, shortcut="Space"):
                st.session_state.estado = "conduciendo"
                st.rerun()
        else:
            if st.button(" VER TELEMETRÍA Y PODIO [Espacio]", type="primary", use_container_width=True, shortcut="Space"):
                st.session_state.estado = "telemetria"
                st.rerun()

    
    # ESTADO q4: TELEMETRÍA FINAL, GRÁFICAS HVPLOT Y PODIO
    
    elif estado == "telemetria":
        st.subheader(f" Reporte Final de Telemetría — Piloto: {nombre_piloto}")

        todos_los_tiempos = st.session_state.tiempos_atento + st.session_state.tiempos_distraido
        stats_globales = calcular_estadisticas_muestrales(todos_los_tiempos)
        costo_celular = evaluar_costo_distraccion(
            st.session_state.tiempos_atento,
            st.session_state.tiempos_distraido,
            velocidad_kmh
        )

        pct_inhibicion = (
            (st.session_state.aciertos_nogo / st.session_state.total_nogo) * 100.0
            if st.session_state.total_nogo > 0 else 100.0
        )

        diagnostico = clasificar_aptitud_vial(stats_globales["media_ms"], pct_inhibicion)
        st.success(f"**Diagnóstico Oficial:** {diagnostico}")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("TR Promedio", f"{stats_globales['media_ms']} ms")
        m2.metric("Desviación Estándar", f"{stats_globales['desviacion_ms']} ms")
        m3.metric("Control Inhibitorio", f"{pct_inhibicion:.0f}%")
        m4.metric(
            "Costo Celular (Δd)",
            f"+{costo_celular['metros_extra']} m" if costo_celular["disponible"] else "N/A",
            delta=f"+{costo_celular['delta_tr_ms']} ms" if costo_celular["disponible"] else None,
            delta_color="inverse"
        )

        if not st.session_state.guardado_en_csv and stats_globales["n_validos"] > 0:
            guardar_resultado_ranking(
                nombre_piloto,
                velocidad_kmh,
                clima_seleccionado,
                stats_globales["media_ms"],
                round(pct_inhibicion, 1),
                costo_celular["metros_extra"]
            )
            st.session_state.guardado_en_csv = True

        if len(st.session_state.historial_tramos) > 0:
            df_tramos = pd.DataFrame(st.session_state.historial_tramos)

            st.markdown("### 1. Descomposición Cinemática por Tramo ($d_r$ vs. $d_f$)")
            barras_distancia = df_tramos.hvplot.bar(
                x="Tramo",
                y=["Distancia Reacción (m)", "Distancia Frenado (m)"],
                stacked=True,
                color=["#F59E0B", "#3B82F6"],
                ylabel="Distancia recorrida (metros)",
                xlabel="Ensayos de Frenado",
                title=f"Distancia Total vs. Posición del Conejo ({distancia_obstaculo} m)",
                height=340,
                legend="top_left"
            )
            linea_conejo = hv.HLine(distancia_obstaculo).opts(
                color="#DC2626", line_dash="dashed", line_width=2.5
            )
            mostrar_grafico_hvplot(barras_distancia * linea_conejo, altura=370)

            st.markdown("### 2. Comparativa Cognitiva: Conducción Atenta vs. Distracción Móvil")
            df_comparativa = df_tramos.groupby("Condición", as_index=False)[["TR (ms)", "Distancia Total (m)"]].mean()
            barras_cognitivas = df_comparativa.hvplot.bar(
                x="Condición",
                y="TR (ms)",
                color="Condición",
                cmap={"Atento": "#10B981", "Con Celular": "#EF4444"},
                ylabel="Tiempo de Reacción Medio (ms)",
                title="Incremento del Tiempo de Reacción por Notificación",
                height=310,
                legend=False
            )
            mostrar_grafico_hvplot(barras_cognitivas, altura=340)

        if os.path.exists(ARCHIVO_RANKING):
            st.markdown("### 🏆 Podio de reflejos.")
            df_rank = pd.read_csv(ARCHIVO_RANKING).sort_values(by="TR Promedio (ms)", ascending=True)
            st.markdown(generar_podio_html(df_rank), unsafe_allow_html=True)
            st.dataframe(df_rank, use_container_width=True, hide_index=True)

        if st.button(" JUGAR NUEVA PARTIDA (SIGUIENTE PARTICIPANTE)", type="primary", use_container_width=True):
            reiniciar_prueba()
            st.rerun()


if __name__ == "__main__":
    main()