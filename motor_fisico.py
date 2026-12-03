import math

GRAVEDAD = 9.81                     # Aceleración gravitacional terrestre (m/s^2)
TR_REFERENCIA_CALIBRACION = 0.785   # Tiempo base calibrado para 51 m a 80 km/h (s)
UMBRAL_MIN_FISIOLOGICO = 0.10       # Límite inferior válido: 100 ms (segundos)
UMBRAL_MAX_ATENCION = 1.50          # Límite superior válido: 1500 ms (segundos)

COEFICIENTES_FRICCION = {
    "Asfalto Seco": 0.75,
    "Pista Mojada (Lluvia)": 0.40
}


def convertir_kmh_a_ms(velocidad_kmh):
    """Convierte rapidez de km/h a m/s dividiendo entre 3.6."""
    return velocidad_kmh / 3.6


def calcular_distancia_obstaculo_calibrada(velocidad_kmh, mu):
    """
    Calcula dinámicamente la distancia a la que aparece el conejo según la
    velocidad y el clima, calibrada a TR_ref = 0.785 s (51 m a 80 km/h en seco).
    """
    v = convertir_kmh_a_ms(velocidad_kmh)
    d_ref = (v * TR_REFERENCIA_CALIBRACION) + ((v ** 2) / (2.0 * mu * GRAVEDAD))
    distancia_redondeada = int(round(d_ref))
    return float(max(25, distancia_redondeada))



def calcular_distancias_frenado(velocidad_kmh, tiempo_reaccion_s, mu, distancia_obstaculo):
    """
    Calcula distancia de reacción (MRU), distancia de frenado (MRUV),
    distancia total y evalúa colisión frente a distancia_obstaculo.
    """
    v = convertir_kmh_a_ms(velocidad_kmh)

    d_reaccion = v * tiempo_reaccion_s
    d_frenado = (v ** 2) / (2.0 * mu * GRAVEDAD)
    d_total = d_reaccion + d_frenado

    margen = distancia_obstaculo - d_total
    colision = d_total >= distancia_obstaculo

    return {
        "velocidad_ms": round(v, 2),
        "d_reaccion": round(d_reaccion, 2),
        "d_frenado": round(d_frenado, 2),
        "d_total": round(d_total, 2),
        "margen": round(margen, 2),
        "colision": colision
    }


def filtrar_tiempos_validos(lista_tiempos):
    """Retiene tiempos dentro del rango fisiológico [0.10 s, 1.50 s]."""
    validos = []
    anticipaciones = 0

    for t in lista_tiempos:
        if t < UMBRAL_MIN_FISIOLOGICO:
            anticipaciones += 1
        elif t <= UMBRAL_MAX_ATENCION:
            validos.append(t)

    return validos, anticipaciones


def calcular_estadisticas_muestrales(lista_tiempos):
    """Calcula cardinalidad (m), media muestral y desviación estándar muestral."""
    validos, anticipaciones = filtrar_tiempos_validos(lista_tiempos)
    m = len(validos)

    if m == 0:
        return {
            "n_validos": 0,
            "anticipaciones": anticipaciones,
            "media_s": 0.0,
            "media_ms": 0.0,
            "desviacion_ms": 0.0
        }

    suma = 0.0
    for t in validos:
        suma += t
    media_s = suma / m

    if m >= 2:
        suma_cuadrados = 0.0
        for t in validos:
            suma_cuadrados += (t - media_s) ** 2
        desviacion_s = math.sqrt(suma_cuadrados / (m - 1))
    else:
        desviacion_s = 0.0

    return {
        "n_validos": m,
        "anticipaciones": anticipaciones,
        "media_s": round(media_s, 4),
        "media_ms": round(media_s * 1000.0, 1),
        "desviacion_ms": round(desviacion_s * 1000.0, 1)
    }


def evaluar_costo_distraccion(tiempos_atento, tiempos_distraido, velocidad_kmh):
    """Calcula Delta TR y metros adicionales recorridos por usar el celular."""
    stats_atento = calcular_estadisticas_muestrales(tiempos_atento)
    stats_distraido = calcular_estadisticas_muestrales(tiempos_distraido)

    if stats_atento["n_validos"] == 0 or stats_distraido["n_validos"] == 0:
        return {
            "disponible": False,
            "delta_tr_ms": 0.0,
            "metros_extra": 0.0
        }

    delta_tr_s = stats_distraido["media_s"] - stats_atento["media_s"]
    v = convertir_kmh_a_ms(velocidad_kmh)
    metros_extra = v * delta_tr_s

    return {
        "disponible": True,
        "delta_tr_ms": round(delta_tr_s * 1000.0, 1),
        "metros_extra": round(metros_extra, 2)
    }


def clasificar_aptitud_vial(media_tr_ms, porcentaje_inhibicion):
    """Clasifica el desempeño global del piloto mediante reglas condicionales."""
    if media_tr_ms == 0.0:
        return "Sin datos válidos suficientes"
    elif media_tr_ms <= 360.0 and porcentaje_inhibicion >= 80.0:
        return "APTO — Reflejos y control inhibitorio óptimos"
    elif media_tr_ms <= 500.0 and porcentaje_inhibicion >= 50.0:
        return "PRECAUCIÓN — Tiempo de respuesta moderado"
    else:
        return "RIESGO ALTO — Alta probabilidad de colisión"