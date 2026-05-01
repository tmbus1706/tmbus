import os
import time
import requests
from datetime import datetime, timezone

# ── Configuración ──────────────────────────────────────────────
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID        = os.environ["CHAT_ID"]

# Vicente López, Buenos Aires
LAT =  -34.5255
LON =  -58.4797

# Cuántas horas hacia adelante revisar
HORAS_ADELANTE = 6

# Cada cuántos segundos chequear el clima (3600 = 1 hora)
INTERVALO_SEGUNDOS = 3600

# Lluvia mínima (mm) para considerar que "va a llover"
UMBRAL_MM = 0.3
# ──────────────────────────────────────────────────────────────


def obtener_pronostico():
    """Consulta Open-Meteo y devuelve lista de horas con lluvia próxima."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LAT,
        "longitude": LON,
        "hourly": "precipitation,precipitation_probability,weathercode",
        "forecast_days": 1,
        "timezone": "America/Argentina/Buenos_Aires",
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    ahora = datetime.now(timezone.utc).astimezone()
    hora_actual = ahora.hour

    horas_con_lluvia = []
    tiempos = data["hourly"]["time"]
    precip  = data["hourly"]["precipitation"]
    prob    = data["hourly"]["precipitation_probability"]

    for i, t in enumerate(tiempos):
        hora = int(t[11:13])  # "2025-01-01T14:00" → 14
        if hora_actual <= hora < hora_actual + HORAS_ADELANTE:
            if precip[i] >= UMBRAL_MM or prob[i] >= 50:
                horas_con_lluvia.append({
                    "hora": hora,
                    "mm": precip[i],
                    "prob": prob[i],
                })

    return horas_con_lluvia


def enviar_telegram(mensaje):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": mensaje,
        "parse_mode": "HTML",
    }
    requests.post(url, json=payload, timeout=10)


def formatear_alerta(horas):
    lineas = ["🌧️ <b>¡ALERTA DE LLUVIA!</b> — Vicente López\n"]
    lineas.append("Cubrí el electrodoméstico del patio 🏃\n")
    lineas.append("Se espera lluvia en las próximas horas:\n")
    for h in horas:
        lineas.append(f"  • {h['hora']:02d}:00 hs — {h['mm']} mm / {h['prob']}% de prob.")
    return "\n".join(lineas)


def main():
    print("🤖 Bot de lluvia iniciado. Chequeando cada hora...")
    alerta_enviada_hoy = None  # evita spam: solo 1 alerta por "evento"

    while True:
        try:
            ahora_str = datetime.now().strftime("%Y-%m-%d %H:%M")
            print(f"[{ahora_str}] Consultando pronóstico...")

            horas = obtener_pronostico()

            if horas:
                # Crear clave única para este bloque de lluvia (evita repetir)
                clave = "-".join(str(h["hora"]) for h in horas)
                if clave != alerta_enviada_hoy:
                    mensaje = formatear_alerta(horas)
                    enviar_telegram(mensaje)
                    alerta_enviada_hoy = clave
                    print(f"  ✅ Alerta enviada: horas {clave}")
                else:
                    print("  ℹ️  Lluvia detectada pero ya se notificó este bloque.")
            else:
                alerta_enviada_hoy = None  # reset si ya pasó la lluvia
                print("  ☀️  Sin lluvia próxima.")

        except Exception as e:
            print(f"  ❌ Error: {e}")
            # Notificar si hay error grave (opcional)

        time.sleep(INTERVALO_SEGUNDOS)


if __name__ == "__main__":
    main()
