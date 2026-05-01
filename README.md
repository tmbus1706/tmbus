# 🌧️ Bot de Alerta de Lluvia — Vicente López

Bot de Telegram que te avisa cuando va a llover en Vicente López, Buenos Aires.

## Variables de entorno necesarias (configurar en Railway)

| Variable         | Descripción                          |
|-----------------|--------------------------------------|
| `TELEGRAM_TOKEN` | Token de tu bot (dado por BotFather) |
| `CHAT_ID`        | Tu chat ID de Telegram               |

## Cómo deployar en Railway

1. Subí esta carpeta a un repo de GitHub
2. En Railway: New Project → Deploy from GitHub repo
3. Configurá las variables de entorno arriba
4. ¡Listo! Railway lo corre automáticamente 24/7

## Personalización (en bot.py)

- `HORAS_ADELANTE` → cuántas horas a futuro revisar (default: 6)
- `INTERVALO_SEGUNDOS` → cada cuánto chequea (default: 3600 = 1 hora)
- `UMBRAL_MM` → milímetros mínimos para considerar lluvia (default: 0.3)
