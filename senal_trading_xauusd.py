"""
Bot de SENALES TECNICAS (ICT: BOS / CHoCH / EQH / FVG) para XAU/USD -> Discord
================================================================================
Proyecto separado del monitor de noticias. Usa velas REALES (no sinteticas)
de Twelve Data, un proveedor de datos de mercado gratuito (no es un broker,
asi que no tiene restricciones por pais como si las tienen los brokers
regulados -- funciona igual desde cualquier lugar, incluida Espana).

Conceptos que usa (explicados rapido):
  - BOS (Break of Structure): el precio rompe un maximo/minimo importante
    anterior EN LA MISMA direccion de la tendencia -- confirma que la
    tendencia sigue.
  - CHoCH (Change of Character): el precio rompe estructura en direccion
    CONTRARIA a la tendencia que traia -- primera senal de posible cambio
    de direccion.
  - EQH / EQL (Equal Highs / Equal Lows): dos o mas maximos (o minimos)
    casi al mismo nivel -- se interpretan como zonas de liquidez, un
    objetivo comun para el Take Profit.
  - FVG (Fair Value Gap): un hueco de 3 velas donde el precio se movio tan
    rapido que dejo una zona sin operar -- el precio tiende a volver a
    rellenarla. Se reporta como contexto extra en la senal.

Patrones chartistas que tambien reconoce:
  - Doble Techo / Doble Suelo -- con Entry, Stop Loss y Take Profit
    (regla de la "altura del patron" proyectada desde el neckline)
  - Hombro-Cabeza-Hombro (y su version invertida) -- mismo tipo de calculo
  - Triangulos (ascendente, descendente, simetrico) y Cunas (alcista,
    bajista) -- estos se avisan solo como CONTEXTO/SESGO, sin Entry/SL/TP,
    porque necesitan que la persona confirme la ruptura por su cuenta

Boton interactivo en Discord:
  Ademas de las senales automaticas (cada 5 minutos revisa, y solo avisa
  cuando hay algo confirmado), el bot deja un mensaje fijo en el canal con
  un boton "Monitorear compra/venta ahora". Lo puedes presionar en
  cualquier momento y el bot te responde al instante con una foto del
  estado actual (precio, estructura, RSI, tendencia del dia, zonas de
  liquidez y FVG) -- sin esperar a que cierre la siguiente vela.

  IMPORTANTE: para que el boton funcione, este bot ya NO usa un webhook de
  Discord (los webhooks no pueden recibir clics) -- ahora es un bot de
  Discord de verdad, con su propio token. Ver la configuracion mas abajo.

Como conseguir el token del bot (gratis):
  1. Ve a https://discord.com/developers/applications -> "New Application"
  2. Dale un nombre (ej. "Senal XAU") -> "Create"
  3. En el menu de la izquierda, ve a "Bot" -> "Reset Token" -> copialo
     (esto es tu DISCORD_BOT_TOKEN)
  4. En "OAuth2" -> "URL Generator": marca el scope "bot", y en permisos
     marca "Send Messages" y "Embed Links". Copia la URL que se genera
     abajo, abrela en el navegador, y elige tu servidor para invitarlo.
  5. En Discord, activa el "Modo desarrollador" (Ajustes -> Avanzado), luego
     click derecho sobre el canal donde quieres las senales -> "Copiar ID
     del canal" -- eso es tu DISCORD_CHANNEL_ID

De donde salen los datos:
  - Twelve Data (proveedor de datos de mercado, no un broker) via su API
    REST. Da velas reales (Open/High/Low/Close) del simbolo XAU/USD, no
    precios sueltos -- mucho mas preciso que aproximar velas a partir de
    un precio muestreado cada 2 minutos. Plan gratis: 800 consultas al dia
    (el bot usa muchas menos que eso).

Filtro de tendencia diaria:
  Antes de avisar una senal en las velas de 15 minutos, el bot calcula el
  sesgo del dia usando las MISMAS velas de 15 min (no una consulta aparte),
  buscando la primera vela despues de la medianoche de MADRID y comparando
  su apertura contra el precio actual -- asi el "dia" siempre es el dia de
  Madrid, sin depender de en que zona horaria trabaje la API por dentro.
  Si el dia esta alcista, solo avisa senales BUY; si esta bajista, solo
  SELL. Las senales que van en contra del dia se calculan igual por dentro,
  pero no se mandan a Discord.

Filtro de RSI (confirmacion extra, para evitar entradas debiles):
  - BOS/CHoCH: BUY solo se manda si el RSI esta entre 50 y 70 (impulso
    alcista sano, sin estar ya sobrecomprado); SELL solo si esta entre 30
    y 50 (lo mismo al reves).
  - Doble Techo / Hombro-Cabeza-Hombro (patrones de reversion bajista):
    solo se mandan si el RSI estuvo en zona de sobrecompra (>=65) en las
    10 velas antes de confirmarse.
  - Doble Suelo / HCH Invertido (reversion alcista): solo si el RSI estuvo
    en sobreventa (<=35) antes de confirmarse.

Fuente de respaldo:
  Si Twelve Data falla (por ejemplo, se agotan las 800 consultas gratis del
  dia), el bot intenta automaticamente con Alpha Vantage (otra fuente
  gratis, con su propia cuota aparte) antes de rendirse. Avisa a Discord
  una sola vez cuando cambia de fuente, y otra vez cuando Twelve Data
  vuelve a responder -- para no spamear el canal.

Como conseguir la API key de Alpha Vantage (opcional, gratis, solo pide
correo): https://www.alphavantage.co/support/#api-key

Como conseguir la API key (gratis, sin tarjeta, funciona desde Espana):
  1. Ve a https://twelvedata.com y crea una cuenta gratis (solo pide correo)
  2. Tu API key aparece en el panel principal (dashboard) apenas te registras
  3. Pon esa key en la variable de entorno TWELVE_DATA_API_KEY

Mejoras aplicadas (version trader-profesional):
  - RSI con suavizado de Wilder (el metodo real, coincide con TradingView/
    MT4/5) en vez del promedio simple de antes.
  - Stop Loss basado en ATR (volatilidad real de las ultimas 14 velas) en
    vez de un margen fijo -- se adapta a dias tranquilos o movidos.
  - Filtro de tendencia diaria recalculado con velas DIARIAS reales (EMA20)
    en vez de aproximarlo con la apertura/cierre de un solo dia en 15min.
    Se cachea una vez al dia para no gastar consultas de mas.
  - Limite diario de senales de estructura (MAX_SENALES_ESTRUCTURA_POR_DIA)
    para evitar sobre-senalizacion en dias muy choppy.
  - Ventanas de "blackout" configurables para noticias de alto impacto
    (VENTANAS_BLACKOUT_NOTICIAS) -- vacias por defecto, se editan a mano.
  - Historial de senales en CSV local (historial_senales.csv) para poder
    revisar despues el desempeno real del sistema.
  - Filtro de solapamiento de sesiones: las senales de entrada (estructura
    y patrones) solo se mandan durante los 4 solapamientos de mayor
    liquidez (Sidney-Tokio, Tokio-Londres, Londres-Nueva York, Nueva
    York-Sidney). Se puede desactivar con REQUERIR_VENTANA_ALTA_LIQUIDEZ.
  - Confirmacion de liquidez/volumen: usa el volumen real si el proveedor
    lo trae, o la expansion del rango de la vela (proxy) si no -- para
    solo avisar cuando hay participacion real detras del movimiento.

IMPORTANTE -- esto no es asesoria financiera:
  BOS, CHoCH, EQH y FVG son patrones de analisis tecnico (price action /
  "smart money concepts"). Son herramientas de lectura del grafico, no
  garantias. Esta senal es automatica, basada en reglas fijas, y puede
  fallar como cualquier metodo tecnico. Este bot NO ejecuta ninguna orden
  -- solo avisa. La decision de entrar o no es tuya, revisando el grafico.

Requisitos:
    pip install requests discord.py

Configuracion (variables de entorno):
    DISCORD_BOT_TOKEN     -> token de tu bot de Discord (ver arriba)
    DISCORD_CHANNEL_ID    -> ID del canal donde quieres las senales (ver arriba)
    TWELVE_DATA_API_KEY   -> API key gratis de twelvedata.com (ver arriba)
    ALPHA_VANTAGE_API_KEY -> opcional, fuente de respaldo (ver arriba)
"""

import os
import re
import asyncio
import threading
import time
import csv
import json
import hmac
import statistics
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import requests
import discord
from discord.ext import tasks
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

# ---------------------------------------------------------------------------
# SECRETOS (2026-12-13): todas las claves se leen SOLO de variables de entorno (Northflank / Render).
# Para probar en local, copia .env.example a .env y rellenalo: _cargar_env_local() lo lee al arrancar
# sin pisar las variables que ya existan. .env esta en .gitignore: nunca se sube al repositorio.
# ---------------------------------------------------------------------------

def _cargar_env_local(ruta=".env"):
    try:
        with open(ruta, encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if not linea or linea.startswith("#") or "=" not in linea:
                    continue
                nombre, valor = linea.split("=", 1)
                nombre, valor = nombre.strip(), valor.strip().strip('"').strip("'")
                if nombre and nombre not in os.environ:
                    os.environ[nombre] = valor
    except FileNotFoundError:
        pass


_cargar_env_local()


def _clave(valor):
    """True si la clave esta configurada (no vacia ni con el texto de ejemplo de antes)."""
    return bool(valor) and not valor.startswith("PON_AQUI")


# ---------------------------------------------------------------------------
# CONFIGURACION
# ---------------------------------------------------------------------------

DISCORD_BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
DISCORD_CHANNEL_ID = int(os.environ.get("DISCORD_CHANNEL_ID", "0") or "0")
TWELVE_DATA_API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "")

# Fuente de respaldo, opcional: si Twelve Data falla (ej. se agotan las 800
# consultas del dia), el bot intenta con Alpha Vantage antes de rendirse.
# Gratis en https://www.alphavantage.co/support/#api-key (solo pide correo)
ALPHA_VANTAGE_API_KEY = os.environ.get("ALPHA_VANTAGE_API_KEY", "")

# --- Integracion V3 (fusion): API keys nuevas, todas opcionales -- si no se
# configuran, las funciones que las usan simplemente no hacen nada (no
# rompen el resto del bot). ---
# Segunda cuenta de Twelve Data, solo para las velas H1/H4/D1 del
# multi-timeframe -- si falla la cuenta principal, se prueba esta.
TWELVE_DATA_BACKUP_API_KEY = os.environ.get("TWELVE_DATA_BACKUP_API_KEY", "")
# Alpaca (cuenta de bróker, puede ser de paper trading/demo): necesaria para
# la correlacion con el dolar (UUP), el oro via ETF (GLD) y la liquidez del
# SPY. Gratis en https://alpaca.markets/
ALPACA_API_KEY = os.environ.get("ALPACA_API_KEY", "")
ALPACA_SECRET_KEY = os.environ.get("ALPACA_SECRET_KEY", "")

TWELVE_DATA_URL = "https://api.twelvedata.com/time_series"
ALPHA_VANTAGE_URL = "https://www.alphavantage.co/query"
SIMBOLO = "XAU/USD"

MADRID_TZ = ZoneInfo("Europe/Madrid")
NUEVA_YORK_TZ = ZoneInfo("America/New_York")

# Los errores de requests incluyen la URL completa (con ?apikey=...), asi que
# cualquier excepcion que se imprima o se mande a Discord pasa antes por aqui
# para no filtrar las API keys al canal ni a los logs.
_PATRON_SECRETOS = re.compile(r"(apikey|api_key|token)=[^&\s]+", re.IGNORECASE)


def _sin_secretos(texto):
    return _PATRON_SECRETOS.sub(r"\1=***", str(texto))

# Cada cuantos minutos revisamos la estructura
INTERVALO_REVISION_MINUTOS = 5

# Granularidad de las velas que pedimos (15min = velas de 15 minutos)
GRANULARIDAD = "15min"
# Estrategia activa (2026-10-06): "fvg" = estrategia FVG del usuario en modo EXPERIMENTAL
# (para cuenta demo; ver la seccion "ESTRATEGIA FVG"); "clasica" = la logica anterior
# (BOS/CHoCH, patrones, barridos...), que en el backtest de 10 anos pierde.
ESTRATEGIA_SENALES = "fvg"
# La FVG necesita ~5 dias de M15 (FVG de H1/M30 de 24 h + reconstruir el estado del dia);
# sigue siendo 1 sola consulta a Twelve Data.
NUM_VELAS = 500 if ESTRATEGIA_SENALES == "fvg" else 200

# Estado en memoria: si estamos usando la fuente de respaldo ahora mismo,
# para avisar solo una vez cuando cambia (no cada 5 minutos)
_usando_respaldo = False

# Cuantas velas a cada lado necesita un maximo/minimo para considerarse un
# "swing" confirmado (mientras mas alto, menos swings pero mas confiables)
FUERZA_SWING = 2

# Tolerancia para considerar dos maximos (o minimos) como "iguales" (EQH/EQL)
TOLERANCIA_EQH_PCT = 0.05  # 0.05% de diferencia

# Relacion riesgo:beneficio de respaldo, solo si no se encuentra un nivel
# de liquidez (EQH/EQL) claro para usar como Take Profit
RATIO_RIESGO_BENEFICIO_RESPALDO = 2

# Estado en memoria: tendencia de estructura actual ("alcista"/"bajista"/None)
_tendencia_estructura = None

# Guarda el timestamp de la ultima vela ya procesada, para no repetir la
# misma senal mientras se espera a que cierre la siguiente vela de 15 min
_ultima_vela_procesada = None

# Guarda un identificador de cada patron chartista ya avisado, para no
# repetir el mismo patron una y otra vez mientras sigue vigente. Las claves
# usan el TIMESTAMP de la vela, no su indice: la ventana de NUM_VELAS se
# desplaza una posicion con cada vela nueva, asi que un indice cambia cada
# 15 minutos y el mismo patron se volvia a mandar.
_patrones_ya_avisados = set()

# Swings (por timestamp) cuya ruptura ya genero un BOS/CHoCH -- sin esto, cada
# vela que cerraba por encima del mismo swing high volvia a disparar un "BOS".
_swings_rotos = deque(maxlen=100)

# --- ATR (Average True Range): mide la volatilidad real de las ultimas
# velas. Se usa para poner el Stop Loss a una distancia que respira con el
# mercado (mas lejos si el oro esta moviendose mucho, mas cerca si esta
# tranquilo) en vez de un porcentaje fijo que no se adapta al regimen. ---
PERIODO_ATR = 14
MULTIPLICADOR_ATR_SL = 1.2  # cuantos ATR de colchon se dejan mas alla del swing roto

# --- Control de sobre-senalizacion: limite de senales de estructura (BOS/
# CHoCH) que se mandan por dia, para evitar spam en dias muy choppy. Los
# patrones chartistas y los avisos de contexto no cuentan para este limite. ---
MAX_SENALES_ESTRUCTURA_POR_DIA = 6
_contador_senales_hoy = 0
_fecha_contador_senales = None  # se resetea solo cuando cambia el dia (hora Madrid)

# --- Ventanas de "apagon" por noticias de alto impacto: lista de tuplas
# (dia_semana 0=lunes..6=domingo, hora_inicio, hora_fin) en HORA DE MADRID.
# Mientras el momento actual caiga dentro de una ventana, el bot NO manda
# senales nuevas (evita entrar justo antes/despues de un spike por NFP,
# FOMC, IPC, etc). Esta lista es manual -- edita las fechas/horas segun el
# calendario economico de la semana si quieres usarla; vacia por defecto.
# Ejemplo para bloquear el primer viernes de mes entre 14:15 y 14:45 (NFP
# suele publicarse a las 14:30 hora Madrid en horario de verano de EEUU):
#   VENTANAS_BLACKOUT_NOTICIAS = [(4, "14:15", "14:45")]
VENTANAS_BLACKOUT_NOTICIAS = []


def _en_ventana_blackout_noticias():
    """Revisa si el momento actual (hora Madrid) cae dentro de alguna
    ventana configurada en VENTANAS_BLACKOUT_NOTICIAS."""
    if not VENTANAS_BLACKOUT_NOTICIAS:
        return False
    ahora = datetime.now(MADRID_TZ)
    for dia_semana, hora_inicio, hora_fin in VENTANAS_BLACKOUT_NOTICIAS:
        if ahora.weekday() != dia_semana:
            continue
        inicio = datetime.strptime(hora_inicio, "%H:%M").time()
        fin = datetime.strptime(hora_fin, "%H:%M").time()
        if inicio <= ahora.time() <= fin:
            return True
    return False


# =============================================================================
# === INTEGRACION V3 (fusion) -- BLOQUE AGREGADO =============================
# Todo lo de aqui en adelante (hasta el marcador de cierre) es nuevo, portado
# de bot_xauusd_fusion_v3.py a peticion del usuario. Nada de lo que hay
# ARRIBA de este bloque se modifico. Se integraron 3 piezas:
#   1) Score de confianza (PREMIUM/NORMAL) + confirmacion multi-timeframe H1/H4/D1
#   2) Horario operativo fijo + cache de velas (menos consultas a la API)
#   3) Patrones nuevos: Bandera/Banderin + Barrido de liquidez (sweep)
#   4) Correlacion via Alpaca: dolar (UUP), oro via ETF (GLD), liquidez (SPY)
# El modulo de noticias/macro (FRED, EIA, Finnhub, GDELT) del archivo
# original NO se incluyo -- el usuario pidio dejar el bot enfocado solo en
# XAU/USD para eso.
# =============================================================================

# --- 1) Score de confianza: umbrales de clasificacion por calidad ---
SCORE_UMBRAL_PREMIUM = 80
SCORE_UMBRAL_NORMAL = 70  # por debajo: DESCARTADA y NO se envia (igual que BOT_ATLAS y fusion)
SOLO_PREMIUM = True  # True: solo se envian las PREMIUM (>= SCORE_UMBRAL_PREMIUM), como BOT_ATLAS

# --- 1) Multi-timeframe: bonus de confianza si H1/H4/D1 coinciden con la
# direccion de la senal (M15) ---
BONUS_MULTI_TIMEFRAME = 20
_cache_velas_htf = {"h1": {"datos": None, "momento": None},
                     "h4": {"datos": None, "momento": None},
                     "d1": {"datos": None, "momento": None}}
# H1/H4/D1 no cambian de tendencia de un minuto a otro, asi que se cachean
# 60 minutos -- evita gastar 3 consultas extra de la API en cada revision
# de 5 minutos.
CACHE_HTF_MAX_MINUTOS = 60

# --- 2) Horario operativo fijo: fuera de esta ventana (hora Madrid),
# revisar_senal() no hace ninguna consulta nueva a la API -- ahorra cuota
# de verdad, a diferencia del filtro de sesion activa que ya existia (ese
# si consulta, solo que despues no manda la entrada). Por defecto cubre el
# solapamiento Londres-Nueva York con margen. ---
HORA_INICIO_OPERATIVA = "09:00"
HORA_FIN_OPERATIVA = "22:00"

# --- 2) Cache de velas M15: para que las funciones de correlacion (oro via
# GLD, etc.) no vuelvan a pedirle velas a Twelve Data si ya se pidieron
# hace pocos minutos para otra cosa. ---
CACHE_VELAS_MAX_MINUTOS = 6
_cache_velas_m15 = {"datos": None, "momento": None}
_lock_velas = threading.RLock()

# --- 3) Bandera/Banderin (patrones de continuacion) ---
VENTANA_IMPULSO_BANDERA = 6         # velas que forman el "asta" (impulso previo)
VENTANA_CONSOLIDACION_BANDERA = 5   # velas que forman la bandera/banderin (sin la de confirmacion)
UMBRAL_IMPULSO_BANDERA_PCT = 0.5    # movimiento minimo del asta para considerarse impulso real
RATIO_CONSOLIDACION_MAX = 0.5       # la consolidacion debe ser <= 50% del rango del asta

# --- 4) Correlacion via Alpaca: dolar (UUP), oro via ETF (GLD), liquidez (SPY) ---
SIMBOLO_DOLAR = "UUP"
UMBRAL_CAIDA_DOLAR = 1.0
UMBRAL_SUBIDA_DOLAR = 0.1
SIMBOLO_ORO_ETF = "GLD"
# 2026-11-20 (el usuario): se pausa todo lo del oro (FVG, estado del oro, dolar y SPY) para
# centrarse en la caja de USTEC. Con True vuelve todo tal cual.
ORO_ACTIVO = False
INTERVALO_ORO_MINUTOS = 60  # decision del usuario (2026-10-12): antes cada 10 min, demasiados mensajes
SIMBOLO_LIQUIDEZ = "SPY"
UMBRAL_SPREAD = 1.8
UMBRAL_VOLUMEN = 2.0
_historial_spread = deque(maxlen=20)
_historial_volumen = deque(maxlen=20)
# Dedup para no repetir el mismo aviso de correlacion una y otra vez
_ya_notificado_v3 = set()


def _obtener_velas_htf(intervalo, cantidad=60):
    """Pide velas de un timeframe superior (1h, 4h, 1day) a Twelve Data,
    para el multi-timeframe."""
    params = {
        "symbol": SIMBOLO, "interval": intervalo, "outputsize": cantidad,
        "timezone": "UTC", "apikey": TWELVE_DATA_API_KEY,
    }
    r = requests.get(TWELVE_DATA_URL, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    if data.get("status") == "error":
        raise RuntimeError(f"Twelve Data error ({intervalo}): {data.get('message')}")
    velas = []
    for v in data.get("values", []):
        velas.append({
            "t": v["datetime"], "o": float(v["open"]), "h": float(v["high"]),
            "l": float(v["low"]), "c": float(v["close"]),
        })
    velas.reverse()
    return velas


def _obtener_velas_htf_respaldo(intervalo, cantidad=60):
    """Copia de _obtener_velas_htf() usando la segunda cuenta de Twelve Data
    (TWELVE_DATA_BACKUP_API_KEY) -- opcional, si no esta configurada
    simplemente no hay respaldo para las velas H1/H4/D1."""
    if not TWELVE_DATA_BACKUP_API_KEY:
        return []
    params = {
        "symbol": SIMBOLO, "interval": intervalo, "outputsize": cantidad,
        "timezone": "UTC", "apikey": TWELVE_DATA_BACKUP_API_KEY,
    }
    r = requests.get(TWELVE_DATA_URL, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    if data.get("status") == "error":
        raise RuntimeError(f"Twelve Data (respaldo) error ({intervalo}): {data.get('message')}")
    velas = []
    for v in data.get("values", []):
        velas.append({
            "t": v["datetime"], "o": float(v["open"]), "h": float(v["high"]),
            "l": float(v["low"]), "c": float(v["close"]),
        })
    velas.reverse()
    return velas


def _obtener_velas_htf_con_respaldo(intervalo, cantidad=60):
    try:
        return _obtener_velas_htf(intervalo, cantidad)
    except Exception as e:
        print(f"[V3] Twelve Data ({intervalo}, cuenta principal) fallo ({_sin_secretos(e)}), probando cuenta de respaldo...")
        try:
            return _obtener_velas_htf_respaldo(intervalo, cantidad)
        except Exception as e2:
            print(f"[V3] Twelve Data ({intervalo}, respaldo) tambien fallo: {_sin_secretos(e2)}")
            return []


def _obtener_velas_htf_cacheadas(clave_cache, intervalo):
    """Devuelve las velas del timeframe pedido usando cache (60 min)."""
    ahora = datetime.now(MADRID_TZ)
    entrada = _cache_velas_htf[clave_cache]
    if entrada["datos"] is not None and entrada["momento"] is not None:
        if (ahora - entrada["momento"]).total_seconds() < CACHE_HTF_MAX_MINUTOS * 60:
            return entrada["datos"]
    try:
        velas = _obtener_velas_htf_con_respaldo(intervalo)
    except Exception as e:
        print(f"[V3] No se pudieron obtener velas {clave_cache.upper()} para multi-timeframe: {e}")
        velas = entrada["datos"] or []
    _cache_velas_htf[clave_cache] = {"datos": velas, "momento": ahora}
    return velas


def _tendencia_simple_htf(velas, periodo_ema=20):
    """Tendencia simple de un timeframe superior: precio actual vs EMA del
    periodo pedido sobre los cierres. Devuelve 'alcista', 'bajista' o None."""
    if not velas:
        return None
    cierres = [v["c"] for v in velas]
    ema = _ema(cierres, periodo_ema)
    if ema is None:
        return None
    if cierres[-1] > ema:
        return "alcista"
    elif cierres[-1] < ema:
        return "bajista"
    return None


def _confirmacion_multi_timeframe(direccion_senal):
    """Comprueba la tendencia en H1, H4 y D1. Si las 3 coinciden con la
    direccion de la senal (M15), otorga un bonus de confianza -- no bloquea
    la senal si no coinciden, solo suma puntos extra cuando hay alineacion
    total. Devuelve (bonus, detalle_texto)."""
    velas_h1 = _obtener_velas_htf_cacheadas("h1", "1h")
    velas_h4 = _obtener_velas_htf_cacheadas("h4", "4h")
    velas_d1 = _obtener_velas_htf_cacheadas("d1", "1day")

    tendencia_h1 = _tendencia_simple_htf(velas_h1)
    tendencia_h4 = _tendencia_simple_htf(velas_h4)
    tendencia_d1 = _tendencia_simple_htf(velas_d1)

    coinciden = (
        tendencia_h1 == direccion_senal and
        tendencia_h4 == direccion_senal and
        tendencia_d1 == direccion_senal
    )

    detalle = (f"M15: {direccion_senal} | H1: {tendencia_h1 or 'sin dato'} | "
               f"H4: {tendencia_h4 or 'sin dato'} | D1: {tendencia_d1 or 'sin dato'}")

    if coinciden:
        return BONUS_MULTI_TIMEFRAME, detalle
    return 0, detalle


def _calcular_score_confianza(factores):
    """Recibe una lista de tuplas (nombre_factor, cumple: bool, puntos: int)
    y devuelve (score_total, lista_texto_con_checks). El score se limita a
    0-100."""
    score = 0
    lineas = []
    for nombre, cumple, puntos in factores:
        if cumple:
            score += puntos
            lineas.append(f"✅ {nombre}")
        else:
            lineas.append(f"❌ {nombre}")
    score = max(0, min(100, score))
    return score, lineas


def _clasificar_calidad_senal(score):
    """Clasifica la senal segun el score de confianza: >=80 -> PREMIUM,
    >=70 -> NORMAL, menos -> DESCARTADA (no se envia)."""
    if score >= SCORE_UMBRAL_PREMIUM:
        return "PREMIUM"
    elif score >= SCORE_UMBRAL_NORMAL:
        return "NORMAL"
    return "DESCARTADA"


def _etiqueta_calidad_y_score(direccion, factores_base):
    """Junta el bonus de multi-timeframe con los factores base de la senal
    (los que ya paso para llegar hasta aqui) y devuelve una etiqueta lista
    para anteponer al titulo del mensaje, ej. 'BUY ⭐ PREMIUM (92/100)'."""
    bonus_mtf, detalle_mtf = _confirmacion_multi_timeframe(direccion)
    score, _lineas = _calcular_score_confianza(factores_base)
    score = max(0, min(100, score + bonus_mtf))
    calidad = _clasificar_calidad_senal(score)
    # DESCARTADA no llega a enviarse (ver _descartada_por_score); la etiqueta
    # solo aparece en los logs.
    etiquetas = {"PREMIUM": "⭐ PREMIUM", "NORMAL": "NORMAL", "DESCARTADA": "⚠️ BAJA CONFIANZA"}
    return etiquetas[calidad], score, detalle_mtf


def _descartada_por_score(nombre, score):
    """True (y lo deja en el log) si la senal no llega al score minimo: igual
    que BOT_ATLAS y fusion. Con SOLO_PREMIUM el minimo es SCORE_UMBRAL_PREMIUM."""
    minimo = SCORE_UMBRAL_PREMIUM if SOLO_PREMIUM else SCORE_UMBRAL_NORMAL
    if score < minimo:
        print(f"{nombre} descartada por score bajo ({score}/100, minimo {minimo}).")
        return True
    return False


def _dentro_de_horario_operativo():
    """True si la hora actual de Madrid cae dentro de la ventana operativa
    (por defecto 09:00-22:00). Fuera de esta ventana, revisar_senal() no
    hace ninguna consulta nueva a la API."""
    ahora = datetime.now(MADRID_TZ).time()
    inicio = datetime.strptime(HORA_INICIO_OPERATIVA, "%H:%M").time()
    fin = datetime.strptime(HORA_FIN_OPERATIVA, "%H:%M").time()
    return inicio <= ahora <= fin


def _obtener_velas_cacheadas(max_minutos=CACHE_VELAS_MAX_MINUTOS):
    """Devuelve las velas M15 usando cache (unos pocos minutos) -- para que
    las funciones de correlacion (estado del oro, etc.) no gasten una
    consulta nueva a Twelve Data si el ciclo principal ya las pidio hace
    poco. Usa _obtener_velas(), la misma funcion (con su propio respaldo a
    Alpha Vantage) que ya usa revisar_senal().

    max_minutos=0 fuerza una consulta nueva (lo usa revisar_senal(), que
    necesita el dato fresco) y deja el resultado en el cache para los demas."""
    with _lock_velas:
        ahora = datetime.now(MADRID_TZ)
        entrada = _cache_velas_m15
        if max_minutos > 0 and entrada["datos"] and entrada["momento"] is not None:
            if (ahora - entrada["momento"]).total_seconds() < max_minutos * 60:
                return entrada["datos"]
        velas = _obtener_velas()
        if velas:
            # Solo se cachea una respuesta valida: una lista vacia (API caida)
            # no debe tapar durante 6 minutos el ultimo dato bueno.
            _cache_velas_m15["datos"] = velas
            _cache_velas_m15["momento"] = ahora
            return velas
        return entrada["datos"] or []


def _detectar_barrido_liquidez(velas, eqh, eql):
    """Revisa si la ultima o penultima vela supero una zona de liquidez
    conocida (EQH/EQL) pero la ultima vela ya cerro revirtiendo hacia el
    otro lado -- eso sugiere que el movimiento fue a cazar stops antes de
    girar, no una ruptura real. Devuelve una senal independiente del
    BOS/CHoCH normal, o None."""
    if len(velas) < 2:
        return None
    ultima = velas[-1]
    anterior = velas[-2]

    for nivel in eqh:
        margen = nivel * (TOLERANCIA_EQH_PCT / 100)
        supero = anterior["h"] > nivel or ultima["h"] > nivel
        revierte = ultima["c"] < nivel - margen
        if supero and revierte:
            clave = f"barrido_eqh_{round(nivel, 2)}"
            if clave in _patrones_ya_avisados:
                continue
            _patrones_ya_avisados.add(clave)
            return {
                "direccion": "bajista",
                "nivel": nivel,
                "entry": ultima["c"],
                "stop_loss": round(max(anterior["h"], ultima["h"]) * 1.001, 2),
            }

    for nivel in eql:
        margen = nivel * (TOLERANCIA_EQH_PCT / 100)
        supero = anterior["l"] < nivel or ultima["l"] < nivel
        revierte = ultima["c"] > nivel + margen
        if supero and revierte:
            clave = f"barrido_eql_{round(nivel, 2)}"
            if clave in _patrones_ya_avisados:
                continue
            _patrones_ya_avisados.add(clave)
            return {
                "direccion": "alcista",
                "nivel": nivel,
                "entry": ultima["c"],
                "stop_loss": round(min(anterior["l"], ultima["l"]) * 0.999, 2),
            }

    return None


def _detectar_banderas_banderines(velas):
    """Detecta banderas (consolidacion en canal) y banderines (consolidacion
    que converge) tras un movimiento impulsivo, confirmados cuando el
    precio rompe la consolidacion continuando en la direccion del impulso
    previo. Devuelve una lista de patrones (normalmente 0 o 1) con el mismo
    formato que los demas detectores de patrones (nombre, direccion, entry,
    stop_loss, take_profit, detalle, indice)."""
    total_ventana = VENTANA_IMPULSO_BANDERA + VENTANA_CONSOLIDACION_BANDERA + 1
    if len(velas) < total_ventana:
        return []

    velas_asta = velas[-total_ventana:-(VENTANA_CONSOLIDACION_BANDERA + 1)]
    velas_consolidacion = velas[-(VENTANA_CONSOLIDACION_BANDERA + 1):-1]
    vela_confirmacion = velas[-1]

    if not velas_asta or not velas_consolidacion:
        return []

    precio_inicio_asta = velas_asta[0]["o"]
    precio_fin_asta = velas_asta[-1]["c"]
    if precio_inicio_asta == 0:
        return []
    impulso_pct = (precio_fin_asta - precio_inicio_asta) / precio_inicio_asta * 100
    impulso_abs = abs(precio_fin_asta - precio_inicio_asta)

    if abs(impulso_pct) < UMBRAL_IMPULSO_BANDERA_PCT or impulso_abs == 0:
        return []

    direccion_impulso = "alcista" if impulso_pct > 0 else "bajista"

    maximo_consolidacion = max(v["h"] for v in velas_consolidacion)
    minimo_consolidacion = min(v["l"] for v in velas_consolidacion)
    rango_consolidacion = maximo_consolidacion - minimo_consolidacion

    if rango_consolidacion > impulso_abs * RATIO_CONSOLIDACION_MAX:
        return []

    mitad = max(1, len(velas_consolidacion) // 2)
    primera_mitad = velas_consolidacion[:mitad]
    segunda_mitad = velas_consolidacion[mitad:] or primera_mitad
    rango_primera_mitad = max(v["h"] for v in primera_mitad) - min(v["l"] for v in primera_mitad)
    rango_segunda_mitad = max(v["h"] for v in segunda_mitad) - min(v["l"] for v in segunda_mitad)

    if rango_primera_mitad > 0 and rango_segunda_mitad <= rango_primera_mitad * 0.6:
        nombre = "Banderin (pennant)"
    else:
        nombre = "Bandera (flag)"

    cierre_confirmacion = vela_confirmacion["c"]
    patrones = []

    if direccion_impulso == "alcista" and cierre_confirmacion > maximo_consolidacion:
        clave = f"bandera_alcista_{round(maximo_consolidacion, 2)}"
        if clave not in _patrones_ya_avisados:
            _patrones_ya_avisados.add(clave)
            patrones.append({
                "nombre": nombre,
                "direccion": "alcista",
                "entry": cierre_confirmacion,
                "stop_loss": round(minimo_consolidacion * 0.999, 2),
                "take_profit": round(cierre_confirmacion + impulso_abs, 2),
                "detalle": (f"Asta previo de {round(impulso_pct, 2)}% "
                            f"({round(precio_inicio_asta,2)} -> {round(precio_fin_asta,2)}), "
                            f"consolidacion entre {round(minimo_consolidacion,2)} y "
                            f"{round(maximo_consolidacion,2)}, ruptura al alza confirmada."),
                "indice": len(velas) - 1,
            })

    elif direccion_impulso == "bajista" and cierre_confirmacion < minimo_consolidacion:
        clave = f"bandera_bajista_{round(minimo_consolidacion, 2)}"
        if clave not in _patrones_ya_avisados:
            _patrones_ya_avisados.add(clave)
            patrones.append({
                "nombre": nombre,
                "direccion": "bajista",
                "entry": cierre_confirmacion,
                "stop_loss": round(maximo_consolidacion * 1.001, 2),
                "take_profit": round(cierre_confirmacion - impulso_abs, 2),
                "detalle": (f"Asta previo de {round(impulso_pct, 2)}% "
                            f"({round(precio_inicio_asta,2)} -> {round(precio_fin_asta,2)}), "
                            f"consolidacion entre {round(minimo_consolidacion,2)} y "
                            f"{round(maximo_consolidacion,2)}, ruptura a la baja confirmada."),
                "indice": len(velas) - 1,
            })

    return patrones


# --- Correlacion via Alpaca: dolar (UUP) ---

def _obtener_dolar_datos():
    headers = {"APCA-API-KEY-ID": ALPACA_API_KEY, "APCA-API-SECRET-KEY": ALPACA_SECRET_KEY}
    desde = (datetime.now(MADRID_TZ) - timedelta(days=7)).strftime("%Y-%m-%d")
    url_bars = f"https://data.alpaca.markets/v2/stocks/{SIMBOLO_DOLAR}/bars"
    params = {"timeframe": "1Day", "start": desde, "limit": 10}
    data_bars = requests.get(url_bars, headers=headers, params=params, timeout=10).json()
    barras = data_bars.get("bars", [])
    if not barras:
        return None

    maximo_semanal = max(b["h"] for b in barras)
    maximo_previo = max((b["h"] for b in barras[:-1]), default=barras[0]["h"])

    url_snap = f"https://data.alpaca.markets/v2/stocks/{SIMBOLO_DOLAR}/snapshot"
    snap = requests.get(url_snap, headers=headers, timeout=10).json()
    precio_actual = snap["latestTrade"]["p"]

    return precio_actual, maximo_semanal, maximo_previo


def revisar_dolar_maximo_semanal():
    """Avisa cuando el dolar (proxy UUP) cae o rompe su maximo semanal --
    util como contexto de correlacion inversa con el oro. Requiere
    ALPACA_API_KEY/ALPACA_SECRET_KEY configuradas; si no lo estan, no hace
    nada."""
    if en_pausa_fin_de_semana():
        return
    if not (_clave(ALPACA_API_KEY) and _clave(ALPACA_SECRET_KEY)):
        return
    try:
        datos = _obtener_dolar_datos()
        if datos is None:
            return
        precio_actual, maximo_semanal, maximo_previo = datos
        hoy = datetime.now(MADRID_TZ).strftime("%Y-%m-%d")

        caida_pct = round((maximo_semanal - precio_actual) / maximo_semanal * 100, 2)
        clave_caida = f"usd_caida_{hoy}_{int(caida_pct)}"
        if caida_pct >= UMBRAL_CAIDA_DOLAR and clave_caida not in _ya_notificado_v3:
            _ya_notificado_v3.add(clave_caida)
            enviar_discord(
                "DOLAR -- caida desde el maximo semanal",
                f"{SIMBOLO_DOLAR} (proxy del indice dolar)\n"
                f"Maximo de la semana: {maximo_semanal}\n"
                f"Precio actual: {precio_actual}\n"
                f"Caida: {caida_pct}%\n\n"
                f"El dolar debil suele ser favorable para el oro (correlacion inversa).",
                color=0x5DCAA5
            )

        subida_pct = round((precio_actual - maximo_previo) / maximo_previo * 100, 2)
        clave_subida = f"usd_subida_{hoy}_{int(subida_pct)}"
        if precio_actual > maximo_previo and subida_pct >= UMBRAL_SUBIDA_DOLAR and clave_subida not in _ya_notificado_v3:
            _ya_notificado_v3.add(clave_subida)
            enviar_discord(
                "DOLAR -- ruptura del maximo semanal",
                f"{SIMBOLO_DOLAR} (proxy del indice dolar)\n"
                f"Maximo previo de la semana: {maximo_previo}\n"
                f"Precio actual: {precio_actual}\n"
                f"Nueva subida: {subida_pct}%\n\n"
                f"El dolar fuerte suele presionar al oro a la baja (correlacion inversa).",
                color=0xE24B4A
            )
    except Exception as e:
        print(f"[V3] Error Alpaca dolar: {e}")


# --- Correlacion via Alpaca: oro via ETF (GLD), como segunda fuente ---

def _obtener_gld_alpaca():
    if not (_clave(ALPACA_API_KEY) and _clave(ALPACA_SECRET_KEY)):
        return None, None
    try:
        headers = {"APCA-API-KEY-ID": ALPACA_API_KEY, "APCA-API-SECRET-KEY": ALPACA_SECRET_KEY}
        url = f"https://data.alpaca.markets/v2/stocks/{SIMBOLO_ORO_ETF}/snapshot"
        snap = requests.get(url, headers=headers, timeout=10).json()
        precio = snap["latestTrade"]["p"]
        cierre_anterior = snap["prevDailyBar"]["c"]
        cambio_pct = round((precio - cierre_anterior) / cierre_anterior * 100, 2)
        return precio, cambio_pct
    except Exception as e:
        print(f"[V3] Error Alpaca GLD: {e}")
        return None, None


def revisar_estado_oro():
    """Estado del oro combinando Twelve Data (fuente principal, la misma de
    las senales) + Alpaca GLD como segunda referencia. Requiere
    ALPACA_API_KEY/ALPACA_SECRET_KEY; sin ellas, solo muestra Twelve Data."""
    if en_pausa_fin_de_semana() or not _dentro_de_horario_operativo():
        return
    try:
        velas = _obtener_velas_cacheadas()
        if not velas:
            return
        precio_actual = round(velas[-1]["c"], 2)
        tendencia_diaria = _obtener_tendencia_diaria(velas)

        lineas = [
            f"Fuente 1 -- Twelve Data (precio real, mismo dato de las senales):\n"
            f"XAU/USD: {precio_actual} USD por onza troy\n"
            f"Tendencia del dia: {tendencia_diaria or 'sin dato claro'}"
        ]

        precio_gld, cambio_gld = _obtener_gld_alpaca()
        if precio_gld is not None:
            cambio_txt = f" ({'+' if cambio_gld > 0 else ''}{cambio_gld}% hoy)" if cambio_gld is not None else ""
            lineas.append(f"\nFuente 2 -- Alpaca (ETF {SIMBOLO_ORO_ETF}, referencia adicional):\n{round(precio_gld, 2)} USD{cambio_txt}")

        enviar_discord("ORO -- estado (Twelve Data + Alpaca)", "\n".join(lineas), color=0xE8B84B)
    except Exception as e:
        print(f"[V3] Error estado oro: {e}")


# --- Correlacion via Alpaca: liquidez del SPY (spread + volumen) ---

def _mercado_usa_abierto():
    """Sesion regular de la bolsa de EEUU: lunes a viernes 09:30-16:00 hora
    de Nueva York (no contempla festivos)."""
    ahora = datetime.now(NUEVA_YORK_TZ)
    if ahora.weekday() >= 5:
        return False
    minutos = ahora.hour * 60 + ahora.minute
    return 9 * 60 + 30 <= minutos < 16 * 60


def revisar_liquidez_spy():
    """Avisa cuando el spread bid-ask o el volumen del SPY se disparan muy
    por encima de su media reciente -- señal de que algo se esta moviendo
    en el mercado en general. Requiere ALPACA_API_KEY/ALPACA_SECRET_KEY."""
    if en_pausa_fin_de_semana():
        return
    if not (_clave(ALPACA_API_KEY) and _clave(ALPACA_SECRET_KEY)):
        return
    # Fuera de la sesion regular de EEUU el minuteBar/latestQuote del SPY son
    # viejos o de pre/post-market (spreads anchos, volumen casi nulo): eso
    # generaba falsas alarmas y contaminaba la media de referencia.
    if not _mercado_usa_abierto():
        return

    url = f"https://data.alpaca.markets/v2/stocks/{SIMBOLO_LIQUIDEZ}/snapshot"
    headers = {"APCA-API-KEY-ID": ALPACA_API_KEY, "APCA-API-SECRET-KEY": ALPACA_SECRET_KEY}
    try:
        data = requests.get(url, headers=headers, timeout=10).json()
        quote = data["latestQuote"]
        bar = data["minuteBar"]

        spread_actual = round(quote["ap"] - quote["bp"], 4)
        volumen_actual = bar["v"]

        media_spread = statistics.mean(_historial_spread) if _historial_spread else None
        media_volumen = statistics.mean(_historial_volumen) if _historial_volumen else None

        spread_disparado = media_spread and spread_actual > media_spread * UMBRAL_SPREAD
        volumen_disparado = media_volumen and volumen_actual > media_volumen * UMBRAL_VOLUMEN

        if spread_disparado or volumen_disparado:
            detalle = []
            if spread_disparado:
                detalle.append(f"Spread bid-ask: {spread_actual} (media reciente: {round(media_spread, 4)})")
            if volumen_disparado:
                detalle.append(f"Volumen del minuto: {volumen_actual} (media reciente: {round(media_volumen)})")

            enviar_discord(
                "LIQUIDEZ SPY -- movimiento fuera de lo normal",
                f"{SIMBOLO_LIQUIDEZ}\n" + "\n".join(detalle) +
                "\n\nPuede ser una noticia, un movimiento tecnico, o ruido -- revisa el contexto.",
                color=0xEF9F27
            )

        _historial_spread.append(spread_actual)
        _historial_volumen.append(volumen_actual)

    except Exception as e:
        print(f"[V3] Error Alpaca liquidez SPY: {e}")


# =============================================================================
# === FIN INTEGRACION V3 (fusion) ============================================
# =============================================================================


def _resetear_contador_si_cambio_el_dia():
    """El contador de senales de estructura se reinicia solo una vez al
    dia, sincronizado con la medianoche de Madrid."""
    global _contador_senales_hoy, _fecha_contador_senales
    hoy = datetime.now(MADRID_TZ).date()
    if _fecha_contador_senales != hoy:
        _fecha_contador_senales = hoy
        _contador_senales_hoy = 0


# --- Sesiones de mercado (Sidney / Tokio / Londres / Nueva York) ---
# Horario COMPLETO de cada sesion en UTC (no solo el solapamiento) -- entre
# las 4 cubren casi toda la jornada, asi que el bot ya no se salta la mayor
# parte del dia como pasaba solo mirando solapamientos. Sidney cruza la
# medianoche UTC (empieza un dia y termina al siguiente).
SESIONES_HORARIO_UTC = {
    "Sidney": (22, 7),      # 22:00 UTC -> 07:00 UTC del dia siguiente
    "Tokio": (0, 9),        # 00:00 - 09:00 UTC
    "Londres": (7, 16),     # 07:00 - 16:00 UTC
    "Nueva York": (12, 21),  # 12:00 - 21:00 UTC
}
# NOTA: EEUU y Europa cambian de horario de verano/invierno en fechas
# distintas, asi que estas franjas se pueden correr +-1 hora un par de
# semanas al año. Ajusta los numeros si lo notas desalineado. Con estos
# horarios solo queda "muerta" la franja 21:00-22:00 UTC (entre el cierre
# de Nueva York y la apertura de Sidney) -- el lapso mas flojo del dia.

# Si esta en True, el bot solo manda senales de entrada (estructura y
# patrones chartistas) mientras haya AL MENOS UNA sesion abierta -- es
# decir, casi todo el dia salvo esa hora muerta. Si esta en False, manda
# senales a cualquier hora (fuera de fin de semana), sin este filtro.
REQUERIR_SESION_ACTIVA = True


def _sesiones_activas_ahora():
    """Devuelve la lista de sesiones abiertas ahora mismo (puede haber mas
    de una a la vez -- eso es justo un solapamiento de alta liquidez)."""
    hora = datetime.now(timezone.utc).hour
    activas = []
    for nombre, (inicio, fin) in SESIONES_HORARIO_UTC.items():
        if inicio < fin:
            if inicio <= hora < fin:
                activas.append(nombre)
        else:  # la sesion cruza la medianoche UTC (caso de Sidney)
            if hora >= inicio or hora < fin:
                activas.append(nombre)
    return activas


# --- Veredicto del dia por apertura de sesiones ---
# En vez de mirar solo la apertura/cierre de un candle, esto sigue el
# precio contra la apertura de CADA sesion (Tokio, Londres, Nueva York y
# Sidney) a medida que van abriendo durante el dia -- asi el bot va
# "leyendo" como se comporta el precio sesion tras sesion, igual que lo
# haria un trader discrecional siguiendo el dia en vivo, y da un veredicto
# de mayoria (cuantas sesiones ya abiertas quedaron por encima o por debajo
# de su propia apertura).
SESIONES_APERTURA_UTC = [("Tokio", 0), ("Londres", 8), ("Nueva York", 13), ("Sidney", 22)]


def _sesgo_por_apertura_sesiones(velas):
    """Devuelve (detalle, veredicto). 'detalle' es un dict {sesion: sesgo},
    donde sesgo es 'alcista', 'bajista', 'sin cambio' o 'aun no abre hoy'.
    'veredicto' es 'ALCISTA', 'BAJISTA' o 'MIXTO' segun la mayoria de las
    sesiones que ya abrieron hoy (dia UTC)."""
    if not velas:
        return {}, None

    hoy_utc = datetime.now(timezone.utc).date()
    precio_actual = velas[-1]["c"]
    detalle = {}
    votos_alcista = 0
    votos_bajista = 0

    for nombre, hora_inicio in SESIONES_APERTURA_UTC:
        apertura = None
        for v in velas:
            try:
                momento = _parsear_timestamp_utc(v["t"])
            except ValueError:
                continue
            if momento.date() == hoy_utc and momento.hour >= hora_inicio:
                apertura = v["o"]
                break

        if apertura is None:
            detalle[nombre] = "aun no abre hoy"
            continue

        if precio_actual > apertura:
            detalle[nombre] = "alcista"
            votos_alcista += 1
        elif precio_actual < apertura:
            detalle[nombre] = "bajista"
            votos_bajista += 1
        else:
            detalle[nombre] = "sin cambio"

    if votos_alcista > votos_bajista:
        veredicto = "ALCISTA"
    elif votos_bajista > votos_alcista:
        veredicto = "BAJISTA"
    else:
        veredicto = "MIXTO"  # empate, o ninguna sesion con datos todavia

    return detalle, veredicto


def _direccion_del_dia(velas):
    """Direccion del dia de hoy (hora Madrid): apertura de la primera vela del
    dia vs cierre de la ultima. 'alcista', 'bajista' o None si no hay velas
    de hoy todavia."""
    inicio_dia = datetime.now(MADRID_TZ).replace(hour=0, minute=0, second=0, microsecond=0)
    velas_de_hoy = []
    for v in velas:
        try:
            if _parsear_timestamp_utc(v["t"]).astimezone(MADRID_TZ) >= inicio_dia:
                velas_de_hoy.append(v)
        except ValueError:
            continue
    if not velas_de_hoy:
        return None
    apertura, cierre = velas_de_hoy[0]["o"], velas_de_hoy[-1]["c"]
    if cierre > apertura:
        return "alcista"
    if cierre < apertura:
        return "bajista"
    return None


def _tendencia_combinada(tendencia_ema20, direccion_dia):
    """Filtro de tendencia comun a los tres bots: la EMA20 diaria (tendencia
    de fondo) y la direccion del dia tienen que COINCIDIR. Si no coinciden
    devuelve 'mixta' y no se manda ninguna senal (dia de rebote/correccion,
    tipicamente en rango). Si una de las dos no tiene dato, manda la otra."""
    if tendencia_ema20 and direccion_dia:
        return tendencia_ema20 if tendencia_ema20 == direccion_dia else "mixta"
    return tendencia_ema20 or direccion_dia


def _texto_veredicto_sesiones(detalle, veredicto):
    lineas = [f"{nombre}: {sesgo}" for nombre, sesgo in detalle.items()]
    return f"Veredicto del dia: {veredicto} ({' | '.join(lineas)})"


# Multiplicador sobre el promedio/ATR que debe superar la vela actual para
# considerarse que hay "empuje real" (liquidez/volumen) detras del movimiento
MULTIPLICADOR_LIQUIDEZ_VOLUMEN = 1.1


def _confirma_liquidez_y_volumen(velas, atr_actual):
    """Confirma que la vela que disparo la senal tiene participacion real
    detras, no solo ruido. Si Twelve Data trae volumen real para el simbolo
    lo usa (comparado contra el promedio de las ultimas 20 velas). Si no hay
    volumen disponible -- lo habitual en XAU/USD via feeds de forex, que no
    tienen un volumen centralizado como una bolsa -- usa como proxy la
    EXPANSION del rango de la vela (High-Low) frente a su propio ATR: una
    vela con rango bien por encima de lo normal es la huella tipica de que
    entro liquidez de verdad (una zona equal highs/lows barrida con fuerza,
    por ejemplo), no un simple parpadeo de precio.
    Devuelve (True/False, texto explicando que se uso)."""
    ultima = velas[-1]
    volumenes_previos = [v["v"] for v in velas[-21:-1] if v.get("v")]

    if ultima.get("v") and volumenes_previos:
        promedio_vol = sum(volumenes_previos) / len(volumenes_previos)
        if promedio_vol > 0:
            confirma = ultima["v"] >= promedio_vol * MULTIPLICADOR_LIQUIDEZ_VOLUMEN
            return confirma, f"Volumen real: {round(ultima['v'], 2)} vs promedio {round(promedio_vol, 2)}"

    # Fallback: expansion del rango de la vela vs su ATR (proxy de liquidez)
    rango_actual = ultima["h"] - ultima["l"]
    if atr_actual:
        confirma = rango_actual >= atr_actual * MULTIPLICADOR_LIQUIDEZ_VOLUMEN
        return confirma, (f"Sin volumen real disponible del proveedor -- usando expansion de rango "
                           f"como proxy: {round(rango_actual, 2)} vs ATR {round(atr_actual, 2)}")

    # Si ni siquiera hay ATR todavia (arranque del bot), no bloqueamos la senal
    return True, "Sin datos suficientes de volumen/ATR todavia -- filtro de liquidez omitido esta vez"


# --- Historial de senales + seguimiento automatico de resultados ---
# Cada senal de estructura (BOS/CHoCH) o patron que se manda queda registrada
# en un CSV local con un id unico y resultado="PENDIENTE". Mientras la senal
# sigue abierta, en cada revision (cada 5 minutos) se comparan las velas
# nuevas contra el Stop Loss y el Take Profit para saber si ya se resolvio.
# Si no toca ninguno de los dos en un tiempo razonable, se marca TIMEOUT.
# Esto es lo primero que revisa cualquier trader sistematico antes de confiar
# en un algoritmo: saber de verdad cuantas senales ganan y cuantas pierden.
ARCHIVO_HISTORIAL = os.environ.get("ARCHIVO_HISTORIAL", "historial_senales.csv")
ARCHIVO_SENALES_ABIERTAS = os.environ.get("ARCHIVO_SENALES_ABIERTAS", "senales_abiertas.json")
CAMPOS_HISTORIAL = ["id", "hora_madrid", "tipo_evento", "direccion", "entry",
                     "stop_loss", "take_profit", "rsi", "extra", "resultado"]

# Cuantas horas se espera a que una senal toque TP o SL antes de darla por
# expirada (TIMEOUT). XAU/USD en 15min puede tardar en desarrollarse, asi
# que se deja un margen amplio -- ajustable segun lo que observes en la practica.
TIMEOUT_HORAS_SEGUIMIENTO = 72

# Estado en memoria (y en disco, via ARCHIVO_SENALES_ABIERTAS) de las senales
# que todavia no tocaron ni TP ni SL. Cada una: id, direccion, stop_loss,
# take_profit, abierta_en (ISO UTC), ultima_vela_revisada (timestamp de la
# API, para no re-revisar las mismas velas en cada ciclo).
_senales_abiertas = []
_siguiente_id_senal = 1


def _cargar_senales_abiertas():
    """Recupera las senales abiertas al arrancar el bot, para que un reinicio
    del contenedor (Northflank) no pierda el seguimiento en curso."""
    global _senales_abiertas, _siguiente_id_senal
    try:
        if os.path.isfile(ARCHIVO_SENALES_ABIERTAS):
            with open(ARCHIVO_SENALES_ABIERTAS, "r", encoding="utf-8") as f:
                datos = json.load(f)
                _senales_abiertas = datos.get("abiertas", [])
                _siguiente_id_senal = datos.get("siguiente_id", 1)
    except Exception as e:
        print(f"No se pudo cargar el estado de senales abiertas: {e}")


def _escribir_atomico(ruta, escribir, newline=None):
    """Escribe en un archivo temporal y lo renombra encima del original: si
    el contenedor se reinicia a mitad de escritura, el archivo anterior queda
    intacto en vez de quedar truncado (y perder todo el historial)."""
    temporal = f"{ruta}.tmp"
    with open(temporal, "w", newline=newline, encoding="utf-8") as f:
        escribir(f)
    os.replace(temporal, ruta)


def _guardar_senales_abiertas():
    try:
        estado = {"abiertas": _senales_abiertas, "siguiente_id": _siguiente_id_senal}
        _escribir_atomico(ARCHIVO_SENALES_ABIERTAS, lambda f: json.dump(estado, f))
    except Exception as e:
        print(f"No se pudo guardar el estado de senales abiertas: {e}")


def _registrar_senal_historial(id_senal, tipo_evento, direccion, entry, stop_loss, take_profit,
                                rsi, extra="", resultado="PENDIENTE"):
    """Anade una linea al CSV de historial (con cabecera si no existia).
    Cualquier error aqui se ignora -- no debe tumbar el envio de la senal a
    Discord por un problema de disco."""
    try:
        existe = os.path.isfile(ARCHIVO_HISTORIAL)
        with open(ARCHIVO_HISTORIAL, "a", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            if not existe:
                escritor.writerow(CAMPOS_HISTORIAL)
            escritor.writerow([id_senal, hora_madrid(), tipo_evento, direccion, entry,
                                stop_loss, take_profit, rsi, extra, resultado])
    except Exception as e:
        print(f"No se pudo escribir en el historial de senales: {e}")


def _actualizar_resultado_historial(id_senal, resultado):
    """Reescribe la fila del historial que corresponde a id_senal con el
    resultado final (WIN/LOSS/TIMEOUT), una vez que la senal se resuelve."""
    try:
        if not os.path.isfile(ARCHIVO_HISTORIAL):
            return
        with open(ARCHIVO_HISTORIAL, "r", newline="", encoding="utf-8") as f:
            filas = list(csv.reader(f))
        if not filas:
            return
        cabecera, resto = filas[0], filas[1:]
        try:
            idx_id = cabecera.index("id")
            idx_resultado = cabecera.index("resultado")
        except ValueError:
            print("El historial tiene una cabecera antigua sin columna 'id'/'resultado' -- no se puede actualizar.")
            return
        for fila in resto:
            if len(fila) > idx_id and fila[idx_id] == str(id_senal):
                fila[idx_resultado] = resultado
                break
        def _escribir(f):
            escritor = csv.writer(f)
            escritor.writerow(cabecera)
            escritor.writerows(resto)
        _escribir_atomico(ARCHIVO_HISTORIAL, _escribir, newline="")
    except Exception as e:
        print(f"No se pudo actualizar el resultado en el historial (senal #{id_senal}): {e}")


def _abrir_seguimiento_senal(direccion, entry, stop_loss, take_profit, ultima_vela_ts, tipo_evento=""):
    """Registra una senal nueva como 'abierta' para que _seguir_senales_abiertas
    la vaya revisando en cada ciclo. Devuelve el id asignado."""
    global _siguiente_id_senal
    id_senal = _siguiente_id_senal
    _siguiente_id_senal += 1
    _senales_abiertas.append({
        "id": id_senal,
        "direccion": direccion,
        "tipo_evento": tipo_evento,
        "entry": entry,
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "abierta_en": datetime.now(timezone.utc).isoformat(),
        "ultima_vela_revisada": ultima_vela_ts,
    })
    _guardar_senales_abiertas()
    return id_senal


def _seguir_senales_abiertas(velas):
    """En cada revision, compara las senales todavia abiertas contra las
    velas nuevas (desde la ultima vez que se revisaron) para ver si el
    precio ya toco el Take Profit o el Stop Loss. Si pasa demasiado tiempo
    sin tocar ninguno, la marca como TIMEOUT. Actualiza el CSV de historial
    y avisa en Discord del resultado (como hace ATLAS)."""
    global _senales_abiertas
    if not _senales_abiertas:
        return

    ahora_utc = datetime.now(timezone.utc)
    marcas = [v["t"] for v in velas]
    huerfanas = []  # senales cuya ultima vela revisada ya no esta en el rango pedido

    senales_restantes = []
    for senal in _senales_abiertas:
        resultado = None

        try:
            idx_desde = marcas.index(senal["ultima_vela_revisada"]) + 1
        except ValueError:
            # La vela de referencia ya no esta en el rango de NUM_VELAS pedido
            # (senal muy vieja) -- revisamos desde la primera vela disponible.
            idx_desde = 0
            huerfanas.append(senal["id"])

        for v in velas[idx_desde:]:
            if senal["direccion"] == "alcista":
                toco_sl = v["l"] <= senal["stop_loss"]
                toco_tp = v["h"] >= senal["take_profit"]
            else:
                toco_sl = v["h"] >= senal["stop_loss"]
                toco_tp = v["l"] <= senal["take_profit"]

            # Si la misma vela toca ambos niveles, no se puede saber cual paso
            # primero con velas de 15min -- se asume el peor caso (SL primero),
            # como haria cualquier trader conservador revisando el historial.
            if toco_sl:
                resultado = "LOSS"
            elif toco_tp:
                resultado = "WIN"

            senal["ultima_vela_revisada"] = v["t"]
            if resultado:
                break

        if resultado is None:
            abierta_desde = datetime.fromisoformat(senal["abierta_en"])
            if (ahora_utc - abierta_desde) > timedelta(hours=TIMEOUT_HORAS_SEGUIMIENTO):
                resultado = "TIMEOUT"

        if resultado:
            _actualizar_resultado_historial(senal["id"], resultado)
            print(f"Senal #{senal['id']} ({senal['direccion']}) resuelta: {resultado}")
            enviar_discord(*_formatear_resultado(senal, resultado))
        else:
            senales_restantes.append(senal)

    if huerfanas:
        print(f"Senales seguidas desde la primera vela disponible (referencia antigua fuera de rango): {huerfanas}")

    _senales_abiertas = senales_restantes
    _guardar_senales_abiertas()


def _formatear_resultado(senal, resultado):
    """Titulo, texto y color del aviso de Discord cuando una senal toca el
    Take Profit (WIN), el Stop Loss (LOSS) o expira sin tocar ninguno (TIMEOUT).
    Las senales abiertas antes de este cambio no traen tipo_evento/entry."""
    emoji = {"WIN": "\u2705", "LOSS": "\u274c", "TIMEOUT": "\u231b"}[resultado]
    tipo = "BUY" if senal["direccion"] == "alcista" else "SELL"
    evento = f" {senal['tipo_evento']}" if senal.get("tipo_evento") else ""
    titulo = f"{emoji} {resultado} -- senal #{senal['id']} {tipo}{evento} (M15)"
    detalle = {"WIN": "Toco el Take Profit.",
               "LOSS": "Toco el Stop Loss.",
               "TIMEOUT": f"No toco SL ni TP en {TIMEOUT_HORAS_SEGUIMIENTO} h -- se da por cerrada."}[resultado]
    entry = senal.get("entry")
    texto = (f"{detalle}\n"
             + (f"Entry: {entry} | " if entry is not None else "")
             + f"SL: {senal['stop_loss']} | TP: {senal['take_profit']}")
    color = {"WIN": 0x2ECC71, "LOSS": 0xE74C3C, "TIMEOUT": 0x95A5A6}[resultado]
    return titulo, texto, color



# ---------------------------------------------------------------------------
# ESTRATEGIA FVG (EXPERIMENTAL, 2026-10-06) -- la estrategia del usuario, igual
# que la variante V4 del laboratorio (BOT_ATLAS/backtest/estrategias.py --ronda 4):
#  - Sesgo del dia: EMA20 diaria (con el precio actual) Y direccion del dia
#    (apertura del dia en Madrid vs precio) deben coincidir; si no, no se opera.
#  - Continuacion: hoy el precio ya cerro por fuera del maximo (o minimo) de
#    ayer a favor del sesgo, hay FVG a favor sin rellenar en H1 (24 h) y en
#    M30 (24 h), y el precio vuelve a un FVG M15 (de las ultimas 4 h, formado
#    tras la ruptura) y una vela M15 cierra fuera de el a favor -> entrada.
#  - Giro (barrido): una vela M15 perfora con la mecha el maximo/minimo de ayer
#    y cierra dentro -> en las 8 velas siguientes, entrada en un FVG M15 en la
#    direccion del giro (puede ir contra el sesgo).
#  - SL: otro lado del FVG M15 + 0,5 x ATR(14) M15. TP: 2R. 07-20 UTC, max 1 al
#    dia, una operacion a la vez (las que siguen abiertas cuentan).
# En el backtest NO pasa con costes (pierde en 2012-17 y 2018-22): es un
# experimento para observar en demo, NO para dinero real.
# Se reconstruye en cada vela nueva rejugando las ~500 velas M15 (sin estado
# en disco): asi un reinicio no pierde las rupturas/barridos del dia.
# ---------------------------------------------------------------------------

FVG_MAX_POR_DIA = 5  # decision del usuario (2026-10-29): hasta 5 al dia (antes 1); es un tope, no un minimo
FVG_VELAS_DIARIAS = 60
_cache_diarias_fvg = {"velas": [], "momento": None}


def _ep(t):
    return int(_parsear_timestamp_utc(t).timestamp())


def _fvg_ema(valores, n):
    k, out, e = 2 / (n + 1), [], None
    for v in valores:
        e = v if e is None else v * k + e * (1 - k)
        out.append(e)
    return out


def _fvg_atr(velas, n=14):
    out, a, prev = [], None, None
    for v in velas:
        tr = v["h"] - v["l"] if prev is None else max(v["h"] - v["l"], abs(v["h"] - prev), abs(v["l"] - prev))
        a = tr if a is None else (a * (n - 1) + tr) / n
        out.append(a)
        prev = v["c"]
    return out


def _fvg_agregar(velas, seg, dur=900):
    """Velas mayores (UTC) desde M15 y, para cada M15 i, el indice de la ultima
    vela mayor ya cerrada al cierre de i (-1 si ninguna)."""
    mayores, idx, k = [], [], None
    for v in velas:
        t = v["ep"]
        inicio = t - t % seg
        if k is None or mayores[k]["ep"] != inicio:
            mayores.append({"ep": inicio, "o": v["o"], "h": v["h"], "l": v["l"], "c": v["c"]})
            k = len(mayores) - 1
        else:
            m = mayores[k]
            m["h"], m["l"], m["c"] = max(m["h"], v["h"]), min(m["l"], v["l"]), v["c"]
        idx.append(k if inicio + seg <= t + dur else k - 1)
    return mayores, idx


def _fvg_lista(vs):
    """FVG de 3 velas: (j, dir, bajo, alto, j_relleno o None)."""
    out = []
    for j in range(2, len(vs)):
        if vs[j]["l"] > vs[j - 2]["h"]:
            d, lo, hi = 1, vs[j - 2]["h"], vs[j]["l"]
        elif vs[j]["h"] < vs[j - 2]["l"]:
            d, lo, hi = -1, vs[j]["h"], vs[j - 2]["l"]
        else:
            continue
        relleno = None
        for x in range(j + 1, min(len(vs), j + 400)):
            if (d > 0 and vs[x]["l"] <= lo) or (d < 0 and vs[x]["h"] >= hi):
                relleno = x
                break
        out.append((j, d, lo, hi, relleno))
    return out


def _fvg_hay(lista, k, d, ventana):
    for j, dd, lo, hi, rel in reversed(lista):
        if j > k:
            continue
        if j <= k - ventana:
            break
        if dd == d and (rel is None or rel > k):
            return True
    return False


def fvg_simular(velas, diarias):
    """Rejuega la estrategia sobre velas M15 CERRADAS (dicts con t,o,h,l,c) y
    velas diarias CERRADAS (UTC). Devuelve las entradas: dicts con i, dir,
    entry, sl, tp, tipo. Simula tambien la operacion abierta (una a la vez,
    SL antes que TP, 72 h) para reproducir el backtest."""
    for v in velas:
        v.setdefault("ep", _ep(v["t"]))
    for v in diarias:
        v.setdefault("ep", _ep(v["t"]))
    c = [v["c"] for v in velas]
    a15 = _fvg_atr(velas)
    horas = [datetime.fromtimestamp(v["ep"], timezone.utc) for v in velas]
    import bisect
    t_d = [v["ep"] for v in diarias]
    kd = [bisect.bisect_right(t_d, v["ep"] + 900 - 86400) - 1 for v in velas]
    ema_d = _fvg_ema([v["c"] for v in diarias], 20)
    apertura_dia, dia_madrid = {}, []
    for i, v in enumerate(velas):
        dm = horas[i].astimezone(MADRID_TZ).date()
        apertura_dia.setdefault(dm, v["o"])
        dia_madrid.append(dm)
    h1, k1 = _fvg_agregar(velas, 3600)
    m30, k30 = _fvg_agregar(velas, 1800)
    f_h1, f_m30 = _fvg_lista(h1), _fvg_lista(m30)
    por_j = {}
    for f in _fvg_lista(velas):
        por_j.setdefault(f[0], []).append(f)

    def sesgo(i):
        k = kd[i]
        if k < 25:
            return 0
        ema_ahora = c[i] * (2 / 21) + ema_d[k] * (1 - 2 / 21)
        t_ema = 1 if c[i] > ema_ahora else -1
        ap = apertura_dia[dia_madrid[i]]
        t_dia = 1 if c[i] > ap else -1 if c[i] < ap else 0
        return t_ema if t_ema == t_dia else 0

    usados, por_dia, rupturas, barridos = set(), {}, {}, []

    def entrada(i, d, desde_j, tipo):
        o, h, l = velas[i]["o"], velas[i]["h"], velas[i]["l"]
        for j in range(i - 1, max(i - 17, 1), -1):
            if desde_j is not None and j < desde_j:
                break
            for (jj, dd, lo, hi, rel) in por_j.get(j, []):
                if dd != d or (jj, dd) in usados or (rel is not None and rel <= i):
                    continue
                if d > 0 and l <= hi and c[i] > hi and c[i] > o:
                    usados.add((jj, dd))
                    sl = lo - 0.5 * a15[i]
                elif d < 0 and h >= lo and c[i] < lo and c[i] < o:
                    usados.add((jj, dd))
                    sl = hi + 0.5 * a15[i]
                else:
                    continue
                riesgo = abs(c[i] - sl)
                if riesgo <= 0:
                    return None
                return {"i": i, "dir": d, "entry": c[i], "sl": sl, "tp": c[i] + 2 * riesgo * d,
                        "tipo": tipo, "fvg": (lo, hi)}
        return None

    def preparar(i):
        k = kd[i]
        if k < 0:
            return None, None
        pdh, pdl = diarias[k]["h"], diarias[k]["l"]
        dia = horas[i].date()
        if c[i] > pdh:
            rupturas.setdefault((dia, 1), i)
        if c[i] < pdl:
            rupturas.setdefault((dia, -1), i)
        if velas[i]["h"] > pdh and c[i] < pdh:
            barridos.append((i, -1))
        if velas[i]["l"] < pdl and c[i] > pdl:
            barridos.append((i, 1))
        return pdh, pdl

    def evaluar(i):
        d = sesgo(i)
        if d and _fvg_hay(f_h1, k1[i], d, 24) and _fvg_hay(f_m30, k30[i], d, 48):
            r = rupturas.get((horas[i].date(), d))
            if r is not None:
                s = entrada(i, d, r, "continuacion")
                if s:
                    return s
        for (ib, dd) in reversed(barridos):
            if i - ib > 8:
                break
            if ib < i:
                s = entrada(i, dd, ib, "barrido")
                if s:
                    return s
        return None

    entradas, pos = [], None
    for i in range(len(velas)):
        v = velas[i]
        if pos is not None:
            alc = pos["dir"] > 0
            toca_sl = v["l"] <= pos["sl"] if alc else v["h"] >= pos["sl"]
            toca_tp = v["h"] >= pos["tp"] if alc else v["l"] <= pos["tp"]
            if toca_sl or toca_tp or v["ep"] - velas[pos["i"]]["ep"] > 72 * 3600:
                pos = None
            continue
        if i < 200 or not (7 <= horas[i].hour < 20):
            if i >= 200:
                preparar(i)
            continue
        pdh, _ = preparar(i)
        dia = horas[i].date()
        if pdh is None or por_dia.get(dia, 0) >= FVG_MAX_POR_DIA:
            continue
        s = evaluar(i)
        if s:
            por_dia[dia] = por_dia.get(dia, 0) + 1
            entradas.append(s)
            pos = s
    return entradas


def _obtener_diarias_fvg():
    """Velas diarias (UTC) CERRADAS con maximo/minimo, cacheadas 1 hora."""
    ahora = datetime.now(timezone.utc)
    momento = _cache_diarias_fvg["momento"]
    if momento is not None and (ahora - momento).total_seconds() < 3600 and _cache_diarias_fvg["velas"]:
        return _cache_diarias_fvg["velas"]
    params = {"symbol": SIMBOLO, "interval": "1day", "outputsize": FVG_VELAS_DIARIAS,
              "timezone": "UTC", "apikey": TWELVE_DATA_API_KEY}
    r = requests.get(TWELVE_DATA_URL, params=params, timeout=15)
    r.raise_for_status()
    datos = r.json()
    if datos.get("status") == "error":
        raise RuntimeError(f"Twelve Data error (diarias FVG): {datos.get('message')}")
    hoy = ahora.strftime("%Y-%m-%d")
    velas = [{"t": v["datetime"][:10] + " 00:00:00", "o": float(v["open"]), "h": float(v["high"]),
              "l": float(v["low"]), "c": float(v["close"])}
             for v in reversed(datos.get("values", [])) if v["datetime"][:10] < hoy]
    _cache_diarias_fvg.update(velas=velas, momento=ahora)
    return velas


def _hay_fvg_abierta():
    return any(str(s.get("tipo_evento", "")).startswith("FVG") for s in _senales_abiertas)


def _revisar_fvg(velas):
    """Una vela M15 nueva cerrada: rejuega la estrategia y, si la ultima vela
    da entrada, manda la senal experimental y abre su seguimiento."""
    try:
        diarias = _obtener_diarias_fvg()
    except Exception as e:
        print(f"FVG: sin velas diarias ({_sin_secretos(e)}) -- se salta esta vela.")
        return
    if len(diarias) < 26 or len(velas) < 250:
        print(f"FVG: datos insuficientes (M15={len(velas)}, D1={len(diarias)}).")
        return
    copia = [dict(v) for v in velas]
    entradas = fvg_simular(copia, [dict(v) for v in diarias])
    if not entradas or entradas[-1]["i"] != len(copia) - 1:
        return
    if _hay_fvg_abierta():
        print("FVG: hay una operacion FVG abierta -- se ignora la nueva entrada (una a la vez).")
        return
    s = entradas[-1]
    direccion = "alcista" if s["dir"] > 0 else "bajista"
    tipo_txt = "BUY" if s["dir"] > 0 else "SELL"
    if s["tipo"] == "continuacion":
        nivel = "maximo" if s["dir"] > 0 else "minimo"
        motivo = (f"Continuacion: hoy el precio ya rompio el {nivel} de ayer a favor del sesgo del dia, "
                  f"con FVG a favor en H1 y M30.")
        tipo_evento = "FVG continuacion"
    else:
        nivel = "minimo" if s["dir"] > 0 else "maximo"
        motivo = f"Giro: barrido del {nivel} de ayer (mecha fuera y cierre dentro)."
        tipo_evento = "FVG barrido"
    lo, hi = s["fvg"]
    entry, sl, tp = round(s["entry"], 2), round(s["sl"], 2), round(s["tp"], 2)
    enviar_discord(
        f"🧪 FVG EXPERIMENTAL -- {tipo_txt} ({tipo_evento.split()[1]})",
        f"**Entry:** {entry}\n**Stop Loss:** {sl} (tras el FVG M15 + 0,5xATR)\n"
        f"**Take Profit:** {tp} (2R)\n\n"
        f"{motivo}\nRetroceso y rechazo en el FVG M15 {round(lo, 2)} - {round(hi, 2)}.\n\n"
        f"_Estrategia en PRUEBA: en el backtest no gana con costes. Usala solo en cuenta DEMO "
        f"para ver como se comporta. No es asesoria financiera._",
        color=0x7F77DD,
    )
    id_senal = _abrir_seguimiento_senal(direccion, entry, sl, tp, velas[-1]["t"], tipo_evento=tipo_evento)
    _registrar_senal_historial(id_senal, tipo_evento, direccion, entry, sl, tp, None,
                               extra="estrategia=fvg_experimental")


# ---------------------------------------------------------------------------
# NASDAQ "ZONA DE RUIDO" (EN PRUEBA, 2026-10-08) -- convive con la FVG del oro.
# Estudio "Beat the Market" (Zarattini, Aziz y Barbon, 2024), version banda +
# VWAP, replicada en GitHub (Chris-ZZX/spy-intraday-momentum y otros) y probada
# en el laboratorio con NAS100 2010-2020 y 2026 (gana en los tres tramos):
#  - Zona de ruido a cada hora: media de |cierre a esa hora / apertura - 1| de
#    las 14 sesiones anteriores. UB = max(apertura, cierre de ayer) x (1 + ruido),
#    LB = min(apertura, cierre de ayer) x (1 - ruido).
#  - Solo a las :00 y :30 (hora de Nueva York) desde las 10:00, con la vela de
#    5 min que acaba de cerrar: por encima de max(UB, VWAP) -> comprado; por
#    debajo de min(LB, VWAP) -> vendido; entre medias -> fuera.
#  - Todo se cierra al final de la sesion (16:00 NY = 22:00 Madrid).
# Datos: ETF QQQ de Twelve Data (sigue al Nasdaq 100); el usuario opera USTEC,
# por eso los avisos dan las distancias en % y no solo el precio del QQQ.
# Se rejuega la sesion entera en cada revision (sin estado de la posicion en
# disco): solo se guarda que avisos ya se mandaron. Resultados en % del precio.
# ---------------------------------------------------------------------------

NASDAQ_ACTIVO = False  # 2026-10-29: apartado por el usuario (zona de ruido y R1); el codigo sigue
NASDAQ_SIMBOLO = "QQQ"
NASDAQ_DIAS_RUIDO = 14
NASDAQ_VELAS_5M = 1300  # ~16 sesiones de 78 velas de 5 min
NASDAQ_UMBRAL_AVISO_STOP_PCT = 0.05  # solo se avisa de un stop nuevo si se mueve >= 0,05 %
NASDAQ_MAX_RETRASO_MIN = 20  # no se avisan entradas de hace mas de 20 min
# Tras un reinicio tampoco se avisan las entradas decididas mas de 5 min antes de arrancar:
# el disco de Northflank no guarda nasdaq_estado.json entre despliegues y el 12/10 un
# redeploy volvio a mandar la VENTA de las 16:30 Madrid a las 16:47.
NASDAQ_MARGEN_ARRANQUE_MIN = 5
_ARRANQUE_PROCESO = datetime.now(timezone.utc)
# USTEC ~ QQQ x 41,15 (12/10/2026: USTEC ~30.700 con QQQ 746,10). Solo para dar en los
# avisos un nivel y unos puntos ORIENTATIVOS de USTEC; la estrategia decide con el QQQ.
NASDAQ_RATIO_USTEC_QQQ = 41.15
ARCHIVO_HISTORIAL_NASDAQ = os.environ.get("ARCHIVO_HISTORIAL_NASDAQ", "historial_nasdaq.csv")
ARCHIVO_ESTADO_NASDAQ = os.environ.get("ARCHIVO_ESTADO_NASDAQ", "nasdaq_estado.json")
CAMPOS_HISTORIAL_NASDAQ = ["fecha_ny", "direccion", "hora_entrada", "entrada", "hora_salida", "salida",
                           "resultado_pct", "motivo_salida"]
_estado_nasdaq = {"fecha": None, "avisados": [], "avisados_r1": [], "ultima_decision": None, "error_avisado": False}
_lock_nasdaq = threading.Lock()


def _hhmm(minuto):
    return f"{minuto // 60:02d}:{minuto % 60:02d}"


def ruido_simular_dia(dias_previos, barras_hoy, cierre_ayer, sesion_terminada):
    """Rejuega la sesion de hoy. dias_previos: listas de barras de las sesiones
    anteriores (las ultimas NASDAQ_DIAS_RUIDO); barras: dicts con m (minuto del
    dia en NY de la APERTURA de la vela de 5 min), o, h, l, c, v. Devuelve los
    eventos en orden: entrada / stop / salida, con la decision al cierre de la
    vela que acaba a las :00/:30 y el precio de ese cierre."""
    if len(dias_previos) < NASDAQ_DIAS_RUIDO or not barras_hoy or barras_hoy[0]["m"] != 570:
        return []
    apertura = barras_hoy[0]["o"]
    historial = []
    for barras in dias_previos[-NASDAQ_DIAS_RUIDO:]:
        o = barras[0]["o"]
        historial.append({b["m"] + 5: abs(b["c"] / o - 1) for b in barras})
    arriba, abajo = max(apertura, cierre_ayer), min(apertura, cierre_ayer)
    eventos, pos = [], None
    pv = vv = 0.0
    for b in barras_hoy:
        pv += (b["h"] + b["l"] + b["c"]) / 3 * max(b["v"] or 0, 1)
        vv += max(b["v"] or 0, 1)
        fin = b["m"] + 5
        if fin % 30 or fin < 600 or fin >= 960:
            continue
        vals = [h[fin] for h in historial if fin in h]
        if len(vals) < 10:
            continue
        ruido = sum(vals) / len(vals)
        ub, lb, vwap, c = arriba * (1 + ruido), abajo * (1 - ruido), pv / vv, b["c"]
        d = 1 if c > max(ub, vwap) else -1 if c < min(lb, vwap) else 0
        if pos and pos["dir"] != d:
            motivo = "giro" if d else "vuelta a la zona de ruido / VWAP"
            eventos.append({"tipo": "salida", "m": fin, "dir": pos["dir"], "precio": c, "entrada": pos["entrada"],
                            "m_entrada": pos["m"], "motivo": motivo})
            pos = None
        if d:
            stop = max(ub, vwap) if d > 0 else min(lb, vwap)
            if pos is None:
                pos = {"dir": d, "entrada": c, "m": fin, "stop": stop}
                eventos.append({"tipo": "entrada", "m": fin, "dir": d, "precio": c, "stop": stop})
            elif abs(stop - pos["stop"]) / c * 100 >= NASDAQ_UMBRAL_AVISO_STOP_PCT:
                pos["stop"] = stop
                eventos.append({"tipo": "stop", "m": fin, "dir": d, "precio": c, "stop": stop,
                                "entrada": pos["entrada"], "m_entrada": pos["m"]})
    if pos and sesion_terminada:
        ultima = barras_hoy[-1]
        eventos.append({"tipo": "salida", "m": ultima["m"] + 5, "dir": pos["dir"], "precio": ultima["c"],
                        "entrada": pos["entrada"], "m_entrada": pos["m"], "motivo": "cierre de la sesion"})
    return eventos


def _obtener_sesiones_qqq():
    """Velas de 5 min del QQQ en hora de Nueva York, agrupadas por sesion
    (solo 09:30-16:00). Devuelve [(fecha, [barras])] en orden cronologico."""
    params = {"symbol": NASDAQ_SIMBOLO, "interval": "5min", "outputsize": NASDAQ_VELAS_5M,
              "timezone": "America/New_York", "apikey": TWELVE_DATA_API_KEY}
    r = requests.get(TWELVE_DATA_URL, params=params, timeout=20)
    r.raise_for_status()
    datos = r.json()
    if datos.get("status") == "error":
        raise RuntimeError(f"Twelve Data error ({NASDAQ_SIMBOLO}): {datos.get('message')}")
    sesiones = {}
    for v in reversed(datos.get("values", [])):
        t = datetime.strptime(v["datetime"], "%Y-%m-%d %H:%M:%S")
        m = t.hour * 60 + t.minute
        if not 570 <= m < 960:
            continue
        vol = v.get("volume")
        sesiones.setdefault(t.date(), []).append({
            "m": m, "o": float(v["open"]), "h": float(v["high"]), "l": float(v["low"]),
            "c": float(v["close"]), "v": float(vol) if vol not in (None, "") else 0.0})
    return sorted(sesiones.items())


def _cargar_estado_nasdaq():
    try:
        if os.path.isfile(ARCHIVO_ESTADO_NASDAQ):
            with open(ARCHIVO_ESTADO_NASDAQ, "r", encoding="utf-8") as f:
                _estado_nasdaq.update(json.load(f))
    except Exception as e:
        print(f"Nasdaq: no se pudo cargar el estado ({e})")


def _guardar_estado_nasdaq():
    try:
        _escribir_atomico(ARCHIVO_ESTADO_NASDAQ, lambda f: json.dump(_estado_nasdaq, f))
    except Exception as e:
        print(f"Nasdaq: no se pudo guardar el estado ({e})")


def _registrar_operacion_nasdaq(fecha, ev):
    pct = (ev["precio"] / ev["entrada"] - 1) * 100 * ev["dir"]
    try:
        existe = os.path.isfile(ARCHIVO_HISTORIAL_NASDAQ)
        with open(ARCHIVO_HISTORIAL_NASDAQ, "a", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            if not existe:
                escritor.writerow(CAMPOS_HISTORIAL_NASDAQ)
            escritor.writerow([fecha, "compra" if ev["dir"] > 0 else "venta", _hhmm(ev["m_entrada"]),
                               round(ev["entrada"], 2), _hhmm(ev["m"]), round(ev["precio"], 2),
                               round(pct, 3), ev["motivo"]])
    except Exception as e:
        print(f"Nasdaq: no se pudo escribir el historial ({e})")
    return pct


def _pct(a, b):
    return (a / b - 1) * 100


def _hora_ny_madrid(minuto):
    """'15:30 NY / 21:30 Madrid' para un minuto del dia de hoy en Nueva York."""
    hoy = datetime.now(NUEVA_YORK_TZ)
    t = hoy.replace(hour=minuto // 60 % 24, minute=minuto % 60, second=0, microsecond=0)
    return f"{_hhmm(minuto)} NY / {t.astimezone(MADRID_TZ).strftime('%H:%M')} Madrid"


def _entrada_antigua(minuto, m_entrada):
    """True si una entrada no se debe avisar: es de hace demasiado o se decidio
    antes de que arrancara el bot (tras un reinicio no se sabe si ya se aviso)."""
    if minuto - m_entrada > NASDAQ_MAX_RETRASO_MIN:
        return True
    arranque = _ARRANQUE_PROCESO.astimezone(NUEVA_YORK_TZ)
    if arranque.date() != datetime.now(NUEVA_YORK_TZ).date():
        return False
    return m_entrada < arranque.hour * 60 + arranque.minute - NASDAQ_MARGEN_ARRANQUE_MIN


def _ustec(precio_qqq):
    """Nivel aproximado de USTEC a partir del QQQ (orientativo)."""
    return f"{precio_qqq * NASDAQ_RATIO_USTEC_QQQ:,.0f}".replace(",", ".")


def _puntos(pct, precio_qqq):
    """Puntos de USTEC aproximados que supone un % (orientativo)."""
    return abs(pct) / 100 * precio_qqq * NASDAQ_RATIO_USTEC_QQQ


def _formatear_evento_nasdaq(ev):
    """Avisos del Nasdaq: llevan delante 📈 NASDAQ (USTEC) para no confundirlos
    con los del oro, y las distancias en % (para aplicarlas a USTEC)."""
    lado = "COMPRA" if ev["dir"] > 0 else "VENTA"
    hora_txt = _hora_ny_madrid(ev["m"])
    pie = "\n\n_Estrategia en PRUEBA (cuenta DEMO). Señal calculada con el ETF QQQ. No es asesoria financiera._"
    if ev["tipo"] == "entrada":
        dist = abs(_pct(ev["stop"], ev["precio"]))
        return (f"📈🟢 NASDAQ (USTEC) -- {lado}" if ev["dir"] > 0 else f"📈🔴 NASDAQ (USTEC) -- {lado}",
                f"**Entrada:** {lado.lower()} a mercado ahora ({hora_txt}), USTEC ≈ {_ustec(ev['precio'])}.\n"
                f"**Stop de referencia:** {dist:.2f} % {'por debajo' if ev['dir'] > 0 else 'por encima'} de tu "
                f"entrada ≈ **{_puntos(dist, ev['precio']):.0f} puntos** de USTEC.\n"
                f"**Take Profit:** no tiene. Sales cuando el bot te mande 📈⏹️ CERRAR (revisa a las :00 y :30 "
                f"y te avisa si mueve el stop) o, como muy tarde, a las 22:00 Madrid.\n"
                f"_El stop de referencia es donde el bot cerraria en la siguiente revision; si pones un stop "
                f"en el broker, mejor algo mas lejos (p. ej. 0,2 %) para que no te saque una mecha._\n"
                f"QQQ: {ev['precio']:.2f} -> stop {ev['stop']:.2f}" + pie,
                0x1F8FD6)
    if ev["tipo"] == "stop":
        desde_entrada = _pct(ev["stop"], ev["entrada"])
        return (f"📈🔁 NASDAQ (USTEC) -- mover stop de la {lado.lower()}",
                f"**Nuevo stop:** a {desde_entrada:+.2f} % de tu precio de entrada "
                f"(≈ {'+' if desde_entrada >= 0 else '-'}{_puntos(desde_entrada, ev['entrada']):.0f} puntos de USTEC) "
                f"(QQQ: entrada {ev['entrada']:.2f}, stop {ev['stop']:.2f}, precio {ev['precio']:.2f}; "
                f"{hora_txt})." + pie,
                0x5DADE2)
    pct = _pct(ev["precio"], ev["entrada"]) * ev["dir"]
    emoji = "✅" if pct > 0 else "❌"
    return (f"📈⏹️ NASDAQ (USTEC) -- CERRAR {lado} {emoji} {pct:+.2f} %",
            f"**Cerrar la {lado.lower()} ahora** ({hora_txt}). Motivo: {ev['motivo']}.\n"
            f"QQQ: entrada {ev['entrada']:.2f} ({_hhmm(ev['m_entrada'])} NY) -> salida {ev['precio']:.2f}: "
            f"**{pct:+.2f} %** ≈ {'+' if pct >= 0 else '-'}{_puntos(pct, ev['entrada']):.0f} puntos de USTEC "
            f"(sin contar el spread)." + pie,
            0x2ECC71 if pct > 0 else 0xE74C3C)


# ---------------------------------------------------------------------------
# NASDAQ R1 (EN PRUEBA, 2026-10-09) -- estrategia del video de @hobbiecode que
# el usuario mando, SOLO COMPRAS (el espejo en ventas bajo el S1 pierde):
#  - Pivotes clasicos con la sesion de ayer del QQQ (09:30-16:00):
#    P = (max + min + cierre) / 3, R1 = 2P - min.
#  - Primera vez en el dia que 3 velas M15 seguidas (desde las 09:30 NY) tienen
#    el minimo por encima del R1 -> COMPRA al cierre de la tercera (la tercera
#    tiene que cerrar como tarde a las 15:00 NY). Una al dia como mucho.
#  - SL -0,2 % (los "30 puntos" del video con el Nasdaq a 15.000), TP +0,5 %
#    (2,5:1). Si no toca ninguno, se cierra al final de la sesion.
# Laboratorio (NAS100 2010-15 / 2016-20 / 2026, pivotes de la sesion, coste
# 0,8 pb): +0,12 / +0,19 / +0,27 R por operacion, ~1 por semana, 11/11 anos
# positivos (pivotes del dia completo). Usa las mismas velas del QQQ que la
# zona de ruido (sin consultas extra). Resultados en R.
# ---------------------------------------------------------------------------

NASDAQ_R1_ACTIVO = False  # 2026-10-29: apartado por el usuario
NASDAQ_R1_VELAS_SEGUIDAS = 3
NASDAQ_R1_SL_PCT = 0.2
NASDAQ_R1_TP_PCT = 0.5
NASDAQ_R1_ULTIMA_ENTRADA = 900  # la tercera vela M15 cierra como tarde a las 15:00 NY
ARCHIVO_HISTORIAL_NASDAQ_R1 = os.environ.get("ARCHIVO_HISTORIAL_NASDAQ_R1", "historial_nasdaq_r1.csv")
CAMPOS_HISTORIAL_NASDAQ_R1 = ["fecha_ny", "hora_entrada", "entrada", "stop_loss", "take_profit", "r1",
                              "hora_salida", "salida", "resultado", "resultado_r", "resultado_pct"]


def r1_simular_dia(sesion_ayer, barras_hoy, sesion_terminada):
    """Rejuega la estrategia R1 en la sesion de hoy (barras de 5 min, ver
    ruido_simular_dia). Devuelve [entrada] o [entrada, salida]."""
    if not sesion_ayer or not barras_hoy or barras_hoy[0]["m"] != 570:
        return []
    alto = max(b["h"] for b in sesion_ayer)
    bajo = min(b["l"] for b in sesion_ayer)
    pivote = (alto + bajo + sesion_ayer[-1]["c"]) / 3
    r1 = 2 * pivote - bajo
    por_inicio = {b["m"]: b for b in barras_hoy}
    m15 = []
    for inicio in range(570, 960, 15):
        trozo = [por_inicio.get(inicio + k) for k in (0, 5, 10)]
        if any(x is None for x in trozo):
            break  # solo velas M15 completas y seguidas
        m15.append({"m": inicio, "l": min(x["l"] for x in trozo), "c": trozo[-1]["c"]})
    n = NASDAQ_R1_VELAS_SEGUIDAS
    for i in range(n - 1, len(m15)):
        fin = m15[i]["m"] + 15
        if fin > NASDAQ_R1_ULTIMA_ENTRADA:
            break
        if all(v["l"] > r1 for v in m15[i - n + 1:i + 1]):
            entrada = m15[i]["c"]
            sl = entrada * (1 - NASDAQ_R1_SL_PCT / 100)
            tp = entrada * (1 + NASDAQ_R1_TP_PCT / 100)
            eventos = [{"tipo": "entrada", "m": fin, "precio": entrada, "sl": sl, "tp": tp, "r1": r1}]
            for b in barras_hoy:
                if b["m"] < fin:
                    continue
                if b["l"] <= sl:  # si la misma vela toca SL y TP, se asume el SL (peor caso)
                    salida, resultado = min(b["o"], sl), "SL"
                elif b["h"] >= tp:
                    salida, resultado = tp, "TP"
                else:
                    continue
                eventos.append({"tipo": "salida", "m": b["m"] + 5, "precio": salida, "resultado": resultado,
                                "entrada": entrada, "sl": sl, "tp": tp, "m_entrada": fin})
                return eventos
            if sesion_terminada:
                eventos.append({"tipo": "salida", "m": barras_hoy[-1]["m"] + 5, "precio": barras_hoy[-1]["c"],
                                "resultado": "CIERRE", "entrada": entrada, "sl": sl, "tp": tp, "m_entrada": fin})
            return eventos
    return []


def _ruido_comprado_en(eventos_ruido, minuto):
    """True si la zona de ruido tiene una compra abierta en ese minuto."""
    abierta = False
    for ev in eventos_ruido:
        if ev["m"] > minuto:
            break
        if ev["tipo"] == "entrada":
            abierta = ev["dir"] > 0
        elif ev["tipo"] == "salida":
            abierta = False
    return abierta


def _formatear_evento_r1(ev, coincide_ruido=False):
    pie = ("\n\n_Estrategia en PRUEBA (cuenta DEMO), solo compras. Senal calculada con el ETF QQQ. "
           "No es asesoria financiera._")
    hora_txt = _hora_ny_madrid(ev["m"])
    if ev["tipo"] == "entrada":
        aviso = ("\n\nℹ️ La zona de ruido (📈) tambien esta comprada ahora: es la misma idea, "
                 "no dupliques la operacion." if coincide_ruido else "")
        return ("📊🟢 NASDAQ R1 (USTEC) -- COMPRA",
                f"**Entrada:** compra a mercado ahora ({hora_txt}), USTEC ≈ {_ustec(ev['precio'])}: "
                f"3 velas M15 seguidas con el minimo por encima del R1.\n"
                f"**Stop Loss:** {NASDAQ_R1_SL_PCT:.2f} % por debajo de tu entrada ≈ "
                f"**{_puntos(NASDAQ_R1_SL_PCT, ev['precio']):.0f} puntos** de USTEC\n"
                f"**Take Profit:** {NASDAQ_R1_TP_PCT:.2f} % por encima ≈ "
                f"**{_puntos(NASDAQ_R1_TP_PCT, ev['precio']):.0f} puntos** (2,5:1)\n"
                f"Si no toca ninguno, se cierra al final de la sesion (22:00 Madrid).\n"
                f"QQQ: entrada {ev['precio']:.2f} | SL {ev['sl']:.2f} | TP {ev['tp']:.2f} | R1 {ev['r1']:.2f}"
                + aviso + pie, 0x8E44AD)
    r = (ev["precio"] - ev["entrada"]) / (ev["entrada"] - ev["sl"])
    pct = _pct(ev["precio"], ev["entrada"])
    if ev["resultado"] == "TP":
        titulo, detalle, color = f"📊✅ NASDAQ R1 -- TAKE PROFIT {r:+.1f} R", "Toco el Take Profit.", 0x2ECC71
    elif ev["resultado"] == "SL":
        titulo, detalle, color = f"📊❌ NASDAQ R1 -- STOP LOSS {r:+.1f} R", "Toco el Stop Loss.", 0xE74C3C
    else:
        titulo = f"📊⏹️ NASDAQ R1 -- CERRAR la compra {r:+.2f} R"
        detalle = "Cierre de la sesion sin tocar SL ni TP: **cierra la compra ahora**."
        color = 0x2ECC71 if r > 0 else 0xE74C3C
    return (titulo, f"{detalle} ({hora_txt})\nQQQ: entrada {ev['entrada']:.2f} ({_hhmm(ev['m_entrada'])} NY) "
                    f"-> salida {ev['precio']:.2f}: **{r:+.2f} R** ({pct:+.2f} %, sin contar el spread)." + pie, color)


def _registrar_operacion_r1(fecha, entrada_ev, ev):
    r = (ev["precio"] - ev["entrada"]) / (ev["entrada"] - ev["sl"])
    try:
        existe = os.path.isfile(ARCHIVO_HISTORIAL_NASDAQ_R1)
        with open(ARCHIVO_HISTORIAL_NASDAQ_R1, "a", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            if not existe:
                escritor.writerow(CAMPOS_HISTORIAL_NASDAQ_R1)
            escritor.writerow([fecha, _hhmm(ev["m_entrada"]), round(ev["entrada"], 2), round(ev["sl"], 2),
                               round(ev["tp"], 2), round(entrada_ev["r1"], 2), _hhmm(ev["m"]), round(ev["precio"], 2),
                               ev["resultado"], round(r, 3), round(_pct(ev["precio"], ev["entrada"]), 3)])
    except Exception as e:
        print(f"Nasdaq R1: no se pudo escribir el historial ({e})")
    return r


def _procesar_r1(sesiones, barras_hoy, terminada, minuto, hoy, eventos_ruido):
    if not NASDAQ_R1_ACTIVO or len(sesiones) < 2:
        return
    eventos = r1_simular_dia(sesiones[-2][1], barras_hoy, terminada)
    avisados = set(_estado_nasdaq.get("avisados_r1", []))
    for ev in eventos:
        clave = f"{ev['tipo']}|{ev['m']}"
        if clave in avisados:
            continue
        avisados.add(clave)
        if ev["tipo"] == "entrada":
            if _entrada_antigua(minuto, ev["m"]):
                print(f"Nasdaq R1: entrada de las {_hhmm(ev['m'])} NY demasiado antigua o anterior al arranque -- no se avisa.")
                avisados.add("omitida")
                continue
            enviar_discord(*_formatear_evento_r1(ev, _ruido_comprado_en(eventos_ruido, ev["m"])))
        elif "omitida" not in avisados:
            r = _registrar_operacion_r1(hoy, eventos[0], ev)
            print(f"Nasdaq R1: {ev['resultado']} {r:+.2f} R")
            enviar_discord(*_formatear_evento_r1(ev))
    _estado_nasdaq["avisados_r1"] = sorted(avisados)


def _estadisticas_nasdaq_r1():
    if not os.path.isfile(ARCHIVO_HISTORIAL_NASDAQ_R1):
        return None
    with open(ARCHIVO_HISTORIAL_NASDAQ_R1, "r", newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    rs = []
    for fila in filas:
        try:
            rs.append(float(fila["resultado_r"]))
        except (KeyError, ValueError, TypeError):
            continue
    if not rs:
        return None
    equity = pico = caida = 0.0
    for r in rs:
        equity += r
        pico = max(pico, equity)
        caida = max(caida, pico - equity)
    ganancias, perdidas = sum(r for r in rs if r > 0), -sum(r for r in rs if r < 0)
    return {"n": len(rs), "acierto": sum(r > 0 for r in rs) / len(rs) * 100, "total": equity,
            "media": equity / len(rs), "caida": caida, "pf": ganancias / perdidas if perdidas > 0 else None,
            "tp": sum(f.get("resultado") == "TP" for f in filas), "sl": sum(f.get("resultado") == "SL" for f in filas),
            "desde": filas[0].get("fecha_ny", "-")}


def revisar_nasdaq():
    """Cada 5 min (lun-vie): si ya cerro una vela M15 nueva del QQQ (:00/:15/:30/:45
    NY desde las 10:00) o termino la sesion, pide las velas de 5 min, rejuega el dia
    y manda los avisos que falten de la zona de ruido (decide a las :00/:30) y de la
    estrategia R1 (velas M15). Como mucho ~26 consultas al dia."""
    if not NASDAQ_ACTIVO:
        return
    with _lock_nasdaq:
        ahora = datetime.now(NUEVA_YORK_TZ)
        if ahora.weekday() > 4:
            return
        minuto = ahora.hour * 60 + ahora.minute
        if minuto < 600 or minuto > 990:  # 10:00-16:30 NY
            return
        hoy = ahora.date().isoformat()
        if _estado_nasdaq.get("fecha") != hoy:
            _estado_nasdaq.update(fecha=hoy, avisados=[], avisados_r1=[], ultima_decision=None)
        decision = min(minuto - minuto % 15, 960)
        if _estado_nasdaq.get("ultima_decision") == decision or minuto == decision:
            return  # ya procesada, o vela recien cerrada (se da 1 min a Twelve Data para cerrarla)
        try:
            sesiones = _obtener_sesiones_qqq()
        except Exception as e:
            error = _sin_secretos(e)
            print(f"Nasdaq: no se pudieron pedir las velas de {NASDAQ_SIMBOLO} ({error})")
            _estado_nasdaq["ultima_decision"] = decision  # se reintenta en la siguiente vela M15 (no gastar cuota)
            if not _estado_nasdaq.get("error_avisado"):
                _estado_nasdaq["error_avisado"] = True
                enviar_discord("📈 NASDAQ: sin datos del QQQ",
                               f"Twelve Data no devolvio las velas de {NASDAQ_SIMBOLO} ({error}). Si el plan de la "
                               f"clave no incluye el QQQ, el modulo del Nasdaq no podra funcionar. El oro sigue igual.",
                               color=0xEF9F27)
                _guardar_estado_nasdaq()
            return
        _estado_nasdaq["error_avisado"] = False
        if not sesiones or sesiones[-1][0].isoformat() != hoy:
            print("Nasdaq: hoy no hay sesion (festivo) o aun no hay velas.")
            _estado_nasdaq["ultima_decision"] = decision
            _guardar_estado_nasdaq()
            return
        barras_hoy = sesiones[-1][1]
        # la vela que cierra en 'decision' tiene que haber llegado ya (si no, se reintenta en 5 min)
        if decision < 960 and barras_hoy[-1]["m"] + 5 < decision:
            print(f"Nasdaq: aun no llego la vela de las {_hhmm(decision)} NY -- se reintenta.")
            return
        barras_hoy = [b for b in barras_hoy if b["m"] + 5 <= minuto]  # solo velas cerradas
        terminada = minuto >= 960
        previos = [b for _, b in sesiones[:-1] if b and b[0]["m"] == 570 and len(b) >= 70]
        cierre_ayer = sesiones[-2][1][-1]["c"] if len(sesiones) >= 2 else None
        if cierre_ayer is None or len(previos) < NASDAQ_DIAS_RUIDO:
            print(f"Nasdaq: datos insuficientes ({len(previos)} sesiones previas completas).")
            return
        eventos = ruido_simular_dia(previos, barras_hoy, cierre_ayer, terminada)
        avisados = set(_estado_nasdaq.get("avisados", []))
        entradas_avisadas = {k.split("|")[1] for k in avisados if k.startswith("entrada|")}
        for ev in eventos:
            clave = f"{ev['tipo']}|{ev.get('m_entrada', ev['m'])}|{ev['m']}"
            if clave in avisados:
                continue
            avisados.add(clave)
            if ev["tipo"] == "entrada":
                if _entrada_antigua(minuto, ev["m"]):
                    print(f"Nasdaq: entrada de las {_hhmm(ev['m'])} NY demasiado antigua o anterior al arranque -- no se avisa.")
                    continue
                entradas_avisadas.add(str(ev["m"]))
            elif str(ev["m_entrada"]) not in entradas_avisadas:
                continue  # operacion que no se llego a avisar (p. ej. tras un reinicio)
            if ev["tipo"] == "salida":
                pct = _registrar_operacion_nasdaq(hoy, ev)
                print(f"Nasdaq: cierre {'compra' if ev['dir'] > 0 else 'venta'} {pct:+.2f} %")
            enviar_discord(*_formatear_evento_nasdaq(ev))
        _procesar_r1(sesiones, barras_hoy, terminada, minuto, hoy, eventos)
        _estado_nasdaq.update(avisados=sorted(avisados), ultima_decision=decision)
        _guardar_estado_nasdaq()


def _posicion_nasdaq_abierta():
    """Texto de la operacion del Nasdaq abierta segun los avisos de hoy (o None)."""
    entradas = {}
    for k in _estado_nasdaq.get("avisados", []):
        tipo, m_entrada, _ = k.split("|")
        if tipo == "entrada":
            entradas.setdefault(m_entrada, True)
        elif tipo == "salida":
            entradas[m_entrada] = False
    abiertas = [m for m, abierta in entradas.items() if abierta]
    return f"desde las {_hhmm(int(abiertas[-1]))} NY" if abiertas else None


def _estadisticas_nasdaq():
    if not os.path.isfile(ARCHIVO_HISTORIAL_NASDAQ):
        return None
    with open(ARCHIVO_HISTORIAL_NASDAQ, "r", newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    pcts = []
    for fila in filas:
        try:
            pcts.append(float(fila["resultado_pct"]))
        except (KeyError, ValueError, TypeError):
            continue
    if not pcts:
        return None
    equity = pico = caida = 0.0
    for p in pcts:
        equity += p
        pico = max(pico, equity)
        caida = max(caida, pico - equity)
    ganancias, perdidas = sum(p for p in pcts if p > 0), -sum(p for p in pcts if p < 0)
    return {"n": len(pcts), "acierto": sum(p > 0 for p in pcts) / len(pcts) * 100, "total": equity,
            "media": equity / len(pcts), "caida": caida,
            "pf": ganancias / perdidas if perdidas > 0 else None, "desde": filas[0].get("fecha_ny", "-")}


# --- Estadisticas historicas: metricas agregadas sobre el historial ya
# resuelto (WIN/LOSS/TIMEOUT), consultables con el comando de texto !stats
# en el canal de Discord. No se recalculan solas ni se mandan solas -- solo
# cuando alguien las pide. ---

def _calcular_estadisticas_historial(filtro=None):
    """Lee historial_senales.csv y calcula metricas agregadas: senales,
    resueltas, acierto, Profit Factor, resultado acumulado y drawdown maximo
    (todo en multiplos de riesgo R: una perdida cuesta 1R y una ganancia su
    recompensa/riesgo), y el desglose por tipo de evento. 'filtro' recibe la
    fila del CSV y decide si cuenta. Devuelve None si el archivo no existe o
    tiene el formato antiguo (sin columna 'resultado')."""
    if not os.path.isfile(ARCHIVO_HISTORIAL):
        return None

    total = wins = losses = timeouts = pendientes = 0
    suma_ganancias = suma_perdidas = 0.0
    curva_r, por_tipo, primera_fecha = [], {}, None

    with open(ARCHIVO_HISTORIAL, "r", newline="", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        if not lector.fieldnames or "resultado" not in lector.fieldnames:
            return None

        equity = 0.0
        for fila in lector:
            if filtro and not filtro(fila):
                continue
            total += 1
            primera_fecha = primera_fecha or fila.get("hora_madrid", "")
            resultado = fila.get("resultado", "PENDIENTE")
            tipo = por_tipo.setdefault(fila.get("tipo_evento") or "?", {"wins": 0, "losses": 0, "r": 0.0})
            try:
                entry = float(fila["entry"])
                stop_loss = float(fila["stop_loss"])
                take_profit = float(fila["take_profit"])
            except (KeyError, ValueError, TypeError):
                continue

            riesgo = abs(entry - stop_loss)
            recompensa = abs(take_profit - entry)
            if resultado == "WIN":
                wins += 1
                tipo["wins"] += 1
                suma_ganancias += recompensa
                if riesgo > 0:
                    equity += recompensa / riesgo
                    tipo["r"] += recompensa / riesgo
                curva_r.append(equity)
            elif resultado == "LOSS":
                losses += 1
                tipo["losses"] += 1
                tipo["r"] -= 1
                suma_perdidas += riesgo
                equity -= 1
                curva_r.append(equity)
            elif resultado == "TIMEOUT":
                timeouts += 1
            else:
                pendientes += 1

    resueltas = wins + losses
    drawdown_maximo_r = pico = 0.0
    for valor in curva_r:
        pico = max(pico, valor)
        drawdown_maximo_r = max(drawdown_maximo_r, pico - valor)

    return {
        "total": total, "wins": wins, "losses": losses, "timeouts": timeouts, "pendientes": pendientes,
        "win_rate": (wins / resueltas * 100) if resueltas else None,
        "profit_factor": (suma_ganancias / suma_perdidas) if suma_perdidas > 0 else None,
        "resultado_r": curva_r[-1] if curva_r else 0.0,
        "drawdown_maximo_r": drawdown_maximo_r,
        "por_tipo": por_tipo, "desde": primera_fecha,
    }


def _es_fvg(fila):
    return (fila.get("tipo_evento") or "").startswith("FVG")


def _lineas_estadisticas(stats):
    lineas = [
        f"Senales: {stats['total']} (desde {stats['desde'] or '-'})",
        f"WIN: {stats['wins']} | LOSS: {stats['losses']} | Timeout: {stats['timeouts']} | "
        f"Pendientes: {stats['pendientes']}",
        f"Acierto: {round(stats['win_rate'], 1)}%" if stats["win_rate"] is not None
        else "Acierto: sin senales resueltas todavia",
        f"Profit Factor: {round(stats['profit_factor'], 2)}" if stats["profit_factor"]
        else "Profit Factor: sin perdidas aun",
        f"Resultado acumulado: {stats['resultado_r']:+.2f}R | Drawdown maximo: {stats['drawdown_maximo_r']:.2f}R",
    ]
    for tipo, d in sorted(stats["por_tipo"].items(), key=lambda kv: -(kv[1]["wins"] + kv[1]["losses"])):
        if d["wins"] + d["losses"]:
            lineas.append(f"  {tipo}: {d['wins']} WIN / {d['losses']} LOSS ({d['r']:+.2f}R)")
    return lineas


def generar_reporte_estadisticas():
    """Arma el embed que se manda como respuesta al comando !stats: la
    estrategia FVG experimental por un lado y la logica clasica por otro."""
    fvg = _calcular_estadisticas_historial(_es_fvg)
    clasica = _calcular_estadisticas_historial(lambda fila: not _es_fvg(fila))
    nasdaq = _estadisticas_nasdaq() if NASDAQ_ACTIVO else None
    if fvg is None and clasica is None and nasdaq is None and not NASDAQ_ACTIVO:
        return discord.Embed(
            title="Todavia no hay historial utilizable",
            description="En cuanto se mande y se resuelva alguna senal, las estadisticas apareceran aqui.",
            color=0xEF9F27)

    partes = ["**🧪 Estrategia FVG (experimental, demo)**"]
    partes += _lineas_estadisticas(fvg) if fvg and fvg["total"] else ["Sin senales FVG todavia."]
    if clasica and clasica["total"]:
        estado = "activa" if ESTRATEGIA_SENALES == "clasica" else "desactivada"
        partes += ["", f"**Logica clasica ({estado})**"] + _lineas_estadisticas(clasica)
    abiertas = [s_ for s_ in _senales_abiertas]
    if abiertas:
        partes += ["", "**Abiertas ahora:** " + ", ".join(
            f"#{s_['id']} {'BUY' if s_['direccion'] == 'alcista' else 'SELL'} {s_.get('tipo_evento', '')}"
            for s_ in abiertas)]
    if NASDAQ_ACTIVO:
        partes += ["", "**📈 Nasdaq (USTEC) -- zona de ruido (prueba, demo)**"]
        if nasdaq:
            partes += [
                f"Operaciones: {nasdaq['n']} (desde {nasdaq['desde']})",
                f"Acierto: {nasdaq['acierto']:.1f}% | Media: {nasdaq['media']:+.2f} % por operacion",
                f"Resultado acumulado: {nasdaq['total']:+.2f} % | Peor caida: {nasdaq['caida']:.2f} %"
                + (f" | Profit Factor: {nasdaq['pf']:.2f}" if nasdaq["pf"] else ""),
            ]
        else:
            partes.append("Sin operaciones cerradas todavia.")
        abierta = _posicion_nasdaq_abierta() if _estado_nasdaq.get("fecha") == datetime.now(
            NUEVA_YORK_TZ).date().isoformat() else None
        if abierta:
            partes.append(f"Abierta ahora: {abierta}")
        partes.append("_Resultados en % del precio (QQQ), sin contar el spread._")
    if NASDAQ_ACTIVO and NASDAQ_R1_ACTIVO:
        r1 = _estadisticas_nasdaq_r1()
        partes += ["", "**📊 Nasdaq (USTEC) -- R1, solo compras (prueba, demo)**"]
        if r1:
            partes += [
                f"Operaciones: {r1['n']} (desde {r1['desde']}) | TP: {r1['tp']} | SL: {r1['sl']} | "
                f"Cierre de sesion: {r1['n'] - r1['tp'] - r1['sl']}",
                f"Acierto: {r1['acierto']:.1f}% | Media: {r1['media']:+.2f} R por operacion",
                f"Resultado acumulado: {r1['total']:+.2f} R | Peor caida: {r1['caida']:.2f} R"
                + (f" | Profit Factor: {r1['pf']:.2f}" if r1["pf"] else ""),
            ]
        else:
            partes.append("Sin operaciones cerradas todavia.")

    embed = discord.Embed(title="Estadisticas del bot de senales", description="\n".join(partes),
                          color=0x5DCAA5)
    embed.set_footer(text=f"Hora Madrid: {hora_madrid()}")
    return embed


# ---------------------------------------------------------------------------
# !USTEC (2026-10-21): registro de las operaciones MANUALES del usuario en el
# Nasdaq (su regla de la caja: apertura 15:00 -> 16:30 y noche 22:45). Las
# apunta Claude en operaciones_ustec.csv a partir de sus capturas de MetaTrader;
# el bot lee el archivo de main en GitHub (el repo es publico), asi que tras
# aceptar el PR se actualiza solo, sin redeploy. Si GitHub no responde, usa la
# copia que viene con el despliegue.
# ---------------------------------------------------------------------------

ARCHIVO_OPERACIONES_USTEC = os.environ.get("ARCHIVO_OPERACIONES_USTEC", "operaciones_ustec.csv")
URL_OPERACIONES_USTEC = ("https://raw.githubusercontent.com/pradobrianfilip-gtr/senal-xau-trading/"
                         "main/operaciones_ustec.csv")
MESES_CORTOS = ("Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic")
COLOR_USTEC = 0xF57C00


def _leer_operaciones_ustec():
    """Filas del registro (de GitHub o, si falla, de la copia local) y de donde salieron."""
    try:
        r = requests.get(URL_OPERACIONES_USTEC, timeout=10)
        r.raise_for_status()
        return list(csv.DictReader(r.text.splitlines())), "GitHub"
    except Exception as e:
        print(f"!USTEC: no se pudo leer el registro de GitHub ({_sin_secretos(e)}); uso la copia local.")
    with open(ARCHIVO_OPERACIONES_USTEC, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f)), "copia local"


def _num(texto, defecto=None):
    try:
        return float(str(texto).replace(",", "."))
    except (TypeError, ValueError):
        return defecto


def resumen_operaciones_ustec(filas):
    """Por dia y en total: operaciones, ganadoras, perdedoras, sin desglose y euros.
    Una fila es una operacion; si trae 'operaciones' > 1 es un grupo (con sus
    ganadoras/perdedoras si se conocen; si no, cuentan como 'sin desglose')."""
    dias, partes = {}, {}
    for fila in filas:
        fecha, eur = (fila.get("fecha") or "").strip(), _num(fila.get("eur"))
        if not fecha or eur is None:
            continue
        n = int(_num(fila.get("operaciones"), 1) or 1)
        g, p = _num(fila.get("ganadoras")), _num(fila.get("perdedoras"))
        if g is None and p is None:
            g, p = (1 if eur > 0 else 0, 1 if eur < 0 else 0) if n == 1 else (0, 0)
        g, p = int(g or 0), int(p or 0)
        for clave, destino in ((fecha, dias), ((fila.get("estrategia") or "?").strip(), partes)):
            d = destino.setdefault(clave, {"n": 0, "g": 0, "p": 0, "eur": 0.0})
            d["n"] += n
            d["g"] += g
            d["p"] += p
            d["eur"] += eur
    return dict(sorted(dias.items())), partes


def _fecha_corta(fecha_iso):
    try:
        f = datetime.strptime(fecha_iso, "%Y-%m-%d")
        return f"{MESES_CORTOS[f.month - 1]}{f.day:02d}/{f.year % 100:02d}"
    except ValueError:
        return fecha_iso


def _pct(g, p):
    return f"{g / (g + p) * 100:.0f} %" if g + p else "-"


def _eur(x):
    return f"{x:+.2f} €".replace(".", ",")


def _lineas_ustec(filas, detalle=True):
    """Lineas del informe !USTEC para un grupo de filas (una prueba)."""
    dias, partes = resumen_operaciones_ustec(filas)
    if not dias:
        return ["Todavía no hay operaciones apuntadas."]
    lineas, acum = [], {"n": 0, "g": 0, "p": 0, "eur": 0.0}
    for fecha, d in dias.items():
        for k in acum:
            acum[k] += d[k]
        if not detalle:
            continue
        sin = d["n"] - d["g"] - d["p"]
        icono = "✅" if d["eur"] > 0 else "❌" if d["eur"] < 0 else "➖"
        lineas.append(
            f"{icono} **{_fecha_corta(fecha)}:** {d['n']} operaciones -- profit {d['g']} · loss {d['p']}"
            + (f" · sin desglose {sin}" if sin else "")
            + f" · {_pct(d['g'], d['p'])} · {_eur(d['eur'])} _(acumulado {_pct(acum['g'], acum['p'])})_")
    dias_pos = sum(1 for d in dias.values() if d["eur"] > 0)
    dias_neg = sum(1 for d in dias.values() if d["eur"] < 0)
    sin_total = acum["n"] - acum["g"] - acum["p"]
    lineas += [
        "" if detalle else None,
        f"**Total hasta {_fecha_corta(list(dias)[-1])}:** {acum['n']} operaciones -- "
        f"profit **{acum['g']}** · loss **{acum['p']}**"
        + (f" · sin desglose {sin_total}" if sin_total else ""),
        f"**Acierto por operaciones:** {_pct(acum['g'], acum['p'])}",
        f"**Días:** {len(dias)} operados -- {dias_pos} positivos · {dias_neg} negativos "
        f"({dias_pos / len(dias) * 100:.0f} % de días positivos)",
        f"**Resultado:** {_eur(acum['eur'])} ({_eur(acum['eur'] / len(dias))} de media por día)",
    ]
    nombres = {"apertura": "📦 Apertura (15:00 → 16:30)", "noche": "🌙 Noche (caja de las 22:45)"}
    for clave, d in sorted(partes.items()):
        lineas.append(f"{nombres.get(clave, clave)}: {d['n']} ops -- profit {d['g']} · loss {d['p']} · "
                      f"{_pct(d['g'], d['p'])} · {_eur(d['eur'])}")
    return [l for l in lineas if l is not None]


USTEC_MOSTRAR_PRUEBA_2 = False  # 2026-12-03: la 2.0 (cerrada) no sale en !USTEC hasta la prueba nueva


def generar_reporte_ustec():
    """Embed del comando !USTEC. Desde el 2026-11-17 hay dos pruebas (columna
    'prueba': vacia = prueba 1, '2.0' = prueba 2.0 con los avisos del bot y 0,5
    lotes): la 2.0 sale dia a dia y la 1 solo con su total."""
    try:
        filas, fuente = _leer_operaciones_ustec()
    except Exception as e:
        return discord.Embed(title="📈 USTEC -- sin registro",
                             description=f"No se pudo leer el registro de operaciones: {_sin_secretos(e)}",
                             color=0xE24B4A)
    p2 = [f for f in filas if (f.get("prueba") or "").strip() == "2.0"] if USTEC_MOSTRAR_PRUEBA_2 else []
    p1 = [f for f in filas if (f.get("prueba") or "").strip() != "2.0"]
    if not p1 and not p2:
        return discord.Embed(title="📈 USTEC -- sin operaciones",
                             description="Todavia no hay operaciones apuntadas.", color=COLOR_USTEC)
    lineas = []
    if p2:
        lineas += ["🆕 **PRUEBA 2.0** (avisos del bot, desde el 17/11)"] + _lineas_ustec(p2)
    if p1:
        lineas += ([""] if p2 else []) + ["📁 **PRUEBA 1** (12/10 → 13/11, cerrada)"] + _lineas_ustec(p1, detalle=False)
    embed = discord.Embed(title="📈 USTEC -- tus operaciones del Nasdaq", description="\n".join(lineas)[:4096],
                          color=COLOR_USTEC)
    embed.set_footer(text=f"Registro: {fuente} · Hora Madrid: {hora_madrid()}")
    return embed


# ---------------------------------------------------------------------------
# !caja_test (2026-11-15): comprobacion de la regla de la caja del usuario
# (📦 apertura y 🌙 noche) con velas M15 del futuro NQ de Yahoo Finance (casi
# 24 h; de USTEC no hay datos gratis). Simula los ultimos ~60 dias y lo compara
# con sus operaciones reales (operaciones_ustec.csv). NO manda avisos de entrada.
# Reglas (hora de su grafico = Nueva York + 7 h; aqui todo va en hora NY):
#   📦 caja = maximo/minimo de la vela de las 15:00 (08:00 NY); confirma solo la
#      vela de las 16:30 (09:30 NY, apertura), que se ve al cerrar a las 16:45:
#      tiene que cerrar fuera y medir (maximo - minimo) >= 2x la vela de la caja.
#      Las de 15:15 a 16:15 solo se observan (el 13/11 la de las 15:30 dio una
#      compra falsa y la buena fue la venta de las 16:30).
#   🌙 caja = vela de las 22:45 (15:45 NY); lo mismo con la vela de la 01:45 de
#      su grafico (18:45 NY, la 8.a vela tras la caja), que se ve a las 02:00; la
#      caja del viernes, con la del domingo a esa hora (desde el 2026-11-18; antes
#      la vela de la 01:00).
#   Entrada al cierre de esa vela, TP 70 puntos y tres stops para comparar: 0,2 %,
#   el otro lado de la caja y el extremo de la vela de confirmacion. Si una vela
#   M15 toca stop y TP, se mira dentro con las velas M5; si no se sabe, stop.
#   Sin tocar ninguno: cierre a las 16:00 NY (📦) o a las 08:00 NY del dia
#   siguiente (🌙, antes de la caja nueva).
# ---------------------------------------------------------------------------

URL_YAHOO_NQ = "https://query1.finance.yahoo.com/v8/finance/chart/NQ=F"
CAJA_TP_PUNTOS = 70
CAJA_SL_PCT = 0.2
CAJA_CUERPO_MULT = 2.0
CAJA_LOTE = 0.5  # lote "grande" de la prueba 2.0 (ver _caja_lote)
# Prueba 2.0 (2026-11-18, el usuario): cuenta de 200 €; se entra con 0,3 lotes hasta
# triplicarla (600 €) y desde ahi con 0,5. El saldo = 200 € + las operaciones de la
# prueba 2.0 de operaciones_ustec.csv (las apunta Claude).
CAJA_LOTE_INICIAL = 0.3
CAJA_CUENTA_INICIAL = 200.0
CAJA_CUENTA_CAMBIO = 600.0
_caja_lote_cache = {"t": None, "lote": CAJA_LOTE_INICIAL, "saldo": CAJA_CUENTA_INICIAL}
CAJA_EUR_PUNTO_LOTE = 0.89  # USTEC en la cuenta del usuario: ~0,89 € por punto y lote
CAJA_HORAS_GRAFICO_SOBRE_NY = 7
CAJA_CON_STOP = False  # decision del usuario (2026-11-17): sin stop; sale en el TP o en el cierre forzado
CAJA_STOPS = ("sin stop",)  # la regla (2026-12-28: !caja_test ya no compara con stop, decision del usuario)


# ---------------------------------------------------------------------------
# DATOS EN TIEMPO REAL DE USTEC: cTrader Open API (2026-12-03)
#   Yahoo (NQ=F) va ~10 min tarde y a veces da velas a medio cerrar; con las credenciales de
#   cTrader (variables CTRADER_*) las cajas usan las velas de USTEC de la cuenta del usuario,
#   en tiempo real. Si cTrader falla o no hay credenciales, se sigue con Yahoo.
#   Protocolo: JSON por WebSocket (wss://demo|live.ctraderapi.com:5036), mensajes
#   {"clientMsgId", "payloadType", "payload"}; una conexion por consulta.
# ---------------------------------------------------------------------------

def _limpiar_clave(nombre):
    """Variable de cTrader sin comillas, espacios ni caracteres invisibles (al copiar desde el
    movil a veces se cuelan); las claves de cTrader solo llevan letras, numeros, _ y -."""
    return re.sub(r"[^A-Za-z0-9_\-]", "", os.getenv(nombre, ""))


CTRADER_CLIENT_ID = _limpiar_clave("CTRADER_CLIENT_ID")
CTRADER_CLIENT_SECRET = _limpiar_clave("CTRADER_CLIENT_SECRET")
CTRADER_ACCESS_TOKEN = _limpiar_clave("CTRADER_ACCESS_TOKEN")
CTRADER_SIMBOLO = os.getenv("CTRADER_SIMBOLO", "USTEC").strip() or "USTEC"
CTRADER_CUENTA = os.getenv("CTRADER_CUENTA", "").strip()  # numero de cuenta (login) si hay varias
CTRADER_HOSTS = {False: "wss://demo.ctraderapi.com:5036", True: "wss://live.ctraderapi.com:5036"}
CT_APP_AUTH, CT_APP_AUTH_RES = 2100, 2101
CT_ACCOUNT_AUTH, CT_ACCOUNT_AUTH_RES = 2102, 2103
CT_SYMBOLS, CT_SYMBOLS_RES = 2114, 2115
CT_TRENDBARS, CT_TRENDBARS_RES = 2137, 2138
CT_ERROR_RES, CT_OA_ERROR = 50, 2142
CT_CUENTAS, CT_CUENTAS_RES = 2149, 2150
CT_PERIODOS = {5: 5, 15: 7}  # ProtoOATrendbarPeriod: M5 = 5, M15 = 7
CT_TRAMO_DIAS = {5: 5, 15: 20}  # dias por consulta de velas (el servidor limita el rango)
_ctrader = {"cuenta": None, "live": None, "simbolo": None, "nombre": None, "fallo": None, "avisado": False}
_ctrader_lock = threading.Lock()


CTRADER_ACTIVO = False  # 2026-12-03: apagado (la app no autentica); las cajas usan Yahoo y no hay aviso


def ctrader_activo():
    return CTRADER_ACTIVO and bool(CTRADER_CLIENT_ID and CTRADER_CLIENT_SECRET and CTRADER_ACCESS_TOKEN)


class _CTraderError(Exception):
    pass


def _ctrader_conectar(live):
    import websocket  # websocket-client
    return websocket.create_connection(CTRADER_HOSTS[bool(live)], timeout=20)


def _ctrader_pedir(ws, tipo, payload, esperado):
    """Manda un mensaje y espera la respuesta del tipo esperado (ignora latidos y eventos)."""
    mid = f"m{tipo}{time.monotonic_ns() % 10**9}"
    ws.send(json.dumps({"clientMsgId": mid, "payloadType": tipo, "payload": payload}))
    for _ in range(50):
        msg = json.loads(ws.recv())
        pt, pl = msg.get("payloadType"), msg.get("payload") or {}
        if pt in (CT_ERROR_RES, CT_OA_ERROR):
            raise _CTraderError(f"{pl.get('errorCode')}: {pl.get('description', '')}".strip())
        if pt == esperado:
            return pl
    raise _CTraderError(f"sin respuesta {esperado}")


def _ctrader_sesion():
    """Abre una conexion autenticada con la cuenta (la busca la primera vez). Devuelve ws."""
    c = _ctrader
    app = {"clientId": CTRADER_CLIENT_ID, "clientSecret": CTRADER_CLIENT_SECRET}
    if c["cuenta"] is None:
        ws = _ctrader_conectar(False)
        try:
            _ctrader_pedir(ws, CT_APP_AUTH, app, CT_APP_AUTH_RES)
            cuentas = _ctrader_pedir(ws, CT_CUENTAS, {"accessToken": CTRADER_ACCESS_TOKEN},
                                     CT_CUENTAS_RES).get("ctidTraderAccount") or []
        finally:
            ws.close()
        if CTRADER_CUENTA:
            cuentas = [x for x in cuentas if str(x.get("traderLogin")) == CTRADER_CUENTA] or cuentas
        if not cuentas:
            raise _CTraderError("el token no tiene ninguna cuenta de cTrader")
        cuentas.sort(key=lambda x: bool(x.get("isLive")))  # primero las demo
        c["cuenta"], c["live"] = int(cuentas[0]["ctidTraderAccountId"]), bool(cuentas[0].get("isLive"))
        c["login"] = cuentas[0].get("traderLogin")
    ws = _ctrader_conectar(c["live"])
    try:
        _ctrader_pedir(ws, CT_APP_AUTH, app, CT_APP_AUTH_RES)
        _ctrader_pedir(ws, CT_ACCOUNT_AUTH, {"ctidTraderAccountId": c["cuenta"], "accessToken": CTRADER_ACCESS_TOKEN},
                       CT_ACCOUNT_AUTH_RES)
        if c["simbolo"] is None:
            simbolos = _ctrader_pedir(ws, CT_SYMBOLS, {"ctidTraderAccountId": c["cuenta"]}, CT_SYMBOLS_RES).get("symbol") or []
            nombres = {(x.get("symbolName") or "").upper(): x for x in simbolos}
            elegido = nombres.get(CTRADER_SIMBOLO.upper()) or next(
                (x for n, x in nombres.items() if any(k in n for k in ("USTEC", "NAS100", "US100", "NDX"))), None)
            if elegido is None:
                raise _CTraderError(f"no encuentro el simbolo {CTRADER_SIMBOLO}")
            c["simbolo"], c["nombre"] = int(elegido["symbolId"]), elegido.get("symbolName")
        return ws
    except Exception:
        ws.close()
        raise


def _velas_ctrader(dias, minutos=15, ahora=None):
    """Velas cerradas de USTEC (M15 o M5) de los ultimos `dias` dias, t = inicio en hora NY."""
    ahora = ahora or datetime.now(NUEVA_YORK_TZ)
    fin_ms = int(ahora.timestamp() * 1000)
    ini_ms = fin_ms - int(dias * 86400 * 1000)
    tramo = CT_TRAMO_DIAS[minutos] * 86400 * 1000
    velas = {}
    with _ctrader_lock:
        ws = _ctrader_sesion()
        try:
            desde = ini_ms
            while desde < fin_ms:
                hasta = min(desde + tramo, fin_ms)
                res = _ctrader_pedir(ws, CT_TRENDBARS, {
                    "ctidTraderAccountId": _ctrader["cuenta"], "symbolId": _ctrader["simbolo"],
                    "period": CT_PERIODOS[minutos], "fromTimestamp": desde, "toTimestamp": hasta}, CT_TRENDBARS_RES)
                for b in res.get("trendbar") or []:
                    low = b.get("low", 0)
                    t = datetime.fromtimestamp(int(b["utcTimestampInMinutes"]) * 60, NUEVA_YORK_TZ)
                    if t + timedelta(minutes=minutos) > ahora:
                        continue  # vela todavia abierta
                    velas[t] = {"t": t, "o": (low + b.get("deltaOpen", 0)) / 1e5, "h": (low + b.get("deltaHigh", 0)) / 1e5,
                                "l": low / 1e5, "c": (low + b.get("deltaClose", 0)) / 1e5}
                desde = hasta
        finally:
            ws.close()
    return [velas[t] for t in sorted(velas)]


def _dias_rango(rango):
    return {"1d": 1, "5d": 5, "60d": 60}.get(rango, 5)


def _velas_caja(rango="60d", minutos=15):
    """Velas de las cajas: USTEC de cTrader si hay credenciales y responde; si no, el NQ de Yahoo.
    Si cTrader falla, avisa una vez en Discord y sigue con Yahoo."""
    if ctrader_activo():
        try:
            velas = _velas_ctrader(_dias_rango(rango) + (1 if rango == "1d" else 0), minutos)
            if rango == "1d":
                hoy = datetime.now(NUEVA_YORK_TZ).date()
                velas = [v for v in velas if v["t"].date() >= hoy - timedelta(days=1)]
            if velas:
                if _ctrader["fallo"]:
                    print("cTrader: vuelve a responder.")
                _ctrader.update(fallo=None, avisado=False)
                return velas
            raise _CTraderError("sin velas")
        except Exception as e:
            error = _sin_secretos(e)
            print(f"cTrader: sin velas ({error}); uso Yahoo.")
            _ctrader["fallo"] = error
            if not _ctrader["avisado"]:
                _ctrader["avisado"] = True
                enviar_discord("⚠️ USTEC -- cTrader no responde",
                               f"No pude leer las velas de USTEC de cTrader ({error}). Sigo con el NQ de Yahoo "
                               f"(~10 min de retraso). Si dice que el token caducó o no es válido, genera uno nuevo "
                               f"en Playground (openapi.ctrader.com) y cámbialo en Northflank (`CTRADER_ACCESS_TOKEN`).",
                               color=0xE67E22)
    return _velas_nq_yahoo(rango, minutos)


def generar_texto_ctrader():
    """Texto de !ctrader_test: conexion, cuenta, simbolo y ultimas velas M15 (cTrader frente a Yahoo)."""
    if not CTRADER_ACTIVO:
        return "⏸️ cTrader está apagado: las cajas usan el NQ de Yahoo."
    if not ctrader_activo():
        return ("❌ Faltan variables en Northflank: `CTRADER_CLIENT_ID`, `CTRADER_CLIENT_SECRET` y "
                "`CTRADER_ACCESS_TOKEN`. Las cajas siguen con Yahoo.")
    try:
        velas = _velas_ctrader(3, 15)
    except Exception as e:
        cid = CTRADER_CLIENT_ID
        crudo = os.getenv("CTRADER_CLIENT_ID", "")
        return (f"❌ cTrader no responde: {_sin_secretos(e)}\nLas cajas siguen con Yahoo.\n"
                f"Revisión de las variables (sin mostrar las claves):\n"
                f"• `CTRADER_CLIENT_ID`: {len(cid)} caracteres, empieza por `{cid[:5]}…`, "
                f"{'con' if '_' in cid else '**SIN**'} guion bajo"
                + (f" · se quitaron {len(crudo) - len(cid)} caracteres raros (espacios, comillas…)" if len(crudo) != len(cid) else "")
                + f"\n• `CTRADER_CLIENT_SECRET`: {len(CTRADER_CLIENT_SECRET)} caracteres\n"
                f"• `CTRADER_ACCESS_TOKEN`: {len(CTRADER_ACCESS_TOKEN)} caracteres\n"
                f"El Client ID de cTrader es «número_cadena larga» (~50 caracteres) y el Secret, otra cadena (~50).")
    c = _ctrader
    lineas = [f"✅ Conectado a cTrader · cuenta {c.get('login')} ({'real' if c['live'] else 'demo'}) · "
              f"símbolo **{c['nombre']}**", "Últimas velas M15 (hora de tu gráfico):"]
    try:
        yahoo = {v["t"]: v for v in _velas_nq_yahoo("1d", 15)}
    except Exception:
        yahoo = {}
    for v in velas[-4:]:
        y = yahoo.get(v["t"])
        lineas.append(f"`{_caja_hora_grafico(v['t'])}` O {v['o']:.1f} H {v['h']:.1f} L {v['l']:.1f} C {v['c']:.1f} "
                      f"(mide {v['h'] - v['l']:.0f})" + (f" · NQ Yahoo C {y['c']:.1f}" if y else " · Yahoo aún no la tiene"))
    return "\n".join(lineas)


def _velas_nq_yahoo(rango="60d", minutos=15):
    """Velas cerradas del futuro NQ de M15 o M5 (t = inicio de la vela en hora NY)."""
    def pedir(rg):
        r = requests.get(URL_YAHOO_NQ, params={"interval": f"{minutos}m", "range": rg},
                         headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        r.raise_for_status()
        return r.json()["chart"]["result"][0]
    res = pedir(rango)
    # Desde el 31/12/2026 Yahoo devuelve el NQ sin velas con range=1d/5d (con 1mo o mas, si): entonces
    # se piden las de un mes; quien llama ya se queda solo con las del dia que necesita.
    if not res.get("timestamp") and rango in ("1d", "5d"):
        print(f"Yahoo: NQ sin velas con range={rango}; pido 1mo.")
        res = pedir("1mo")
    q = res["indicators"]["quote"][0]
    ahora = datetime.now(NUEVA_YORK_TZ)
    velas = []
    for i, ts in enumerate(res.get("timestamp") or []):
        o, h, l, c = (q[k][i] for k in ("open", "high", "low", "close"))
        t = datetime.fromtimestamp(ts, NUEVA_YORK_TZ)
        if None in (o, h, l, c) or t + timedelta(minutes=minutos) > ahora:
            continue
        velas.append({"t": t, "o": o, "h": h, "l": l, "c": c})
    return velas


def _caja_ruptura(v, caja, doble=True):
    """+1 / -1 si la vela cierra fuera de la caja (y, con doble, mide >= 2x la vela de
    la caja); 0 si no."""
    if doble and v["h"] - v["l"] < CAJA_CUERPO_MULT * (caja["h"] - caja["l"]):
        return 0
    return 1 if v["c"] > caja["h"] else -1 if v["c"] < caja["l"] else 0


def _caja_toca(v, d, sl, tp):
    """(toca el stop, toca el TP) en la vela v; sin stop (sl None) nunca toca el stop."""
    toca_sl = sl is not None and ((v["l"] <= sl) if d > 0 else (v["h"] >= sl))
    return toca_sl, ((v["h"] >= tp) if d > 0 else (v["l"] <= tp))


CAJA_MARGEN_M5 = 5  # pts: la vela M5 tiene que cerrar al menos esto fuera de la caja (2026-11-19)


def _caja_sale_m5(subs, caja):
    """2.a vela de la 📦 (16:45): la primera vela M5 que cierra al menos CAJA_MARGEN_M5 pts
    fuera de la caja marca el sentido y la entrada, dentro de la misma vela M15 (el 19/11
    una M5 cerro 2,5 pts fuera, dio BUY y cayo 1.200 pts). Devuelve (dir, vela M5) o (0, None)."""
    caja = {"h": caja["h"] + CAJA_MARGEN_M5, "l": caja["l"] - CAJA_MARGEN_M5}
    for sub in subs:
        if d := _caja_ruptura(sub, caja, doble=False):
            return d, dict(sub, min=5)
    return 0, None


def _caja_color(v):
    """Sentido de la vela: +1 si cierra por encima de su apertura (verde), -1 si por
    debajo (roja), 0 si cierra igual. Es la 2.a oportunidad de la caja 🌙 (2026-11-18:
    "va en el sentido de lo que determine la vela de las 2:00")."""
    return (v["c"] > v["o"]) - (v["c"] < v["o"])


CAJA_NOCHE_VENTANA = timedelta(hours=3, minutes=15)  # de la vela de la 01:45 a las 05:00 de su grafico
CAJA_DECISIVA_MULT = 1.0  # la vela decisiva mide al menos 1x la vela de la caja


def _caja_decisiva(v, caja):
    """🌙 (2026-11-20, el usuario: "espero a que rompa alguna y cumpla con el potencial de la
    vela"): +1 si la vela es verde y cierra por encima de la caja, -1 si es roja y cierra por
    debajo, y en los dos casos mide (max - min) al menos CAJA_DECISIVA_MULT x la vela de la
    caja; 0 si no (dentro de la caja, color contrario al lado o vela pequena)."""
    if v["h"] - v["l"] < CAJA_DECISIVA_MULT * (caja["h"] - caja["l"]):
        return 0
    c = _caja_color(v)
    return c if (c > 0 and v["c"] > caja["h"]) or (c < 0 and v["c"] < caja["l"]) else 0


def _caja_salida(velas, i, d, limite, sl, m5=None, entrada=None):
    """Sigue la operacion abierta al cierre de la vela i: (vela de salida, precio, motivo).
    Si una vela toca stop y TP, mira sus velas M5 (m5: inicio M15 -> velas M5) para
    saber cual fue primero; si tampoco se sabe, cuenta el stop."""
    tp = (velas[i]["c"] if entrada is None else entrada) + d * CAJA_TP_PUNTOS
    for j in range(i + 1, len(velas)):
        v = velas[j]
        if v["t"] >= limite:  # hueco (pausa o fin de semana): sale a la apertura
            return j, v["o"], "CIERRE"
        toca_sl, toca_tp = _caja_toca(v, d, sl, tp)
        if toca_sl and toca_tp:
            for sub in (m5 or {}).get(v["t"], []):
                sub_sl, sub_tp = _caja_toca(sub, d, sl, tp)
                if sub_sl or sub_tp:
                    toca_tp = sub_tp and not sub_sl
                    break
            toca_sl = not toca_tp
        if toca_sl:
            return j, sl, "SL"
        if toca_tp:
            return j, tp, "TP"
        if v["t"] + timedelta(minutes=15) >= limite:
            return j, v["c"], "CIERRE"
    return None  # sigue abierta (datos hasta ahora)


def _caja_noche_vela(t_caja):
    """Inicio de la vela que confirma la caja 🌙 (vela de las 15:45 NY): la de la
    8.a vela tras la caja, 18:45 NY = 01:45 de su grafico (cierra a las 02:00; aviso
    hacia las 02:00-02:05); la caja del viernes se confirma con la del domingo."""
    vela = t_caja.replace(hour=18, minute=45)
    return vela + timedelta(days=2) if t_caja.weekday() == 4 else vela


def caja_simular(velas, m5=None):
    """Operaciones de la regla de la caja sobre velas M15 cerradas en hora NY, con el
    resultado de cada stop de CAJA_STOPS en op["res"] (el primero tambien en op)."""
    ops, cajas = [], {}
    for i, v in enumerate(velas):
        t = v["t"]
        minuto = t.hour * 60 + t.minute
        if minuto == 8 * 60:
            cajas["apertura"] = {"h": v["h"], "l": v["l"], "vela": t.replace(hour=9, minute=30)}
            continue
        if minuto == 15 * 60 + 45:
            cajas["noche"] = {"h": v["h"], "l": v["l"], "vela": _caja_noche_vela(t)}
            continue
        noche = cajas.get("noche")
        if noche and t >= noche["vela"] + CAJA_NOCHE_VENTANA:
            del cajas["noche"]  # 05:00 de su grafico sin vela decisiva: esa noche no se opera
            noche = None
        if noche and t >= noche["vela"]:
            # 🌙 (2026-11-20): la primera vela decisiva desde la 01:45 (cierra fuera de la caja
            # por el lado de su color y mide al menos lo que la vela de la caja).
            d = _caja_decisiva(v, noche)
            if not d:
                continue
            estrategia, caja, primera, conf = "noche", noche, t == noche["vela"], v
            del cajas["noche"]
        else:
            caja = cajas.get("apertura")
            if not caja or t not in (caja["vela"], caja["vela"] + timedelta(minutes=15)):
                continue
            estrategia = "apertura"
            # 1.a vela (16:30): cierra fuera y mide el doble; si no, se entra dentro de la
            # siguiente (16:45) en cuanto una vela M5 cierra 5 pts o mas fuera de la caja.
            primera = t == caja["vela"]
            conf = v
            if primera:
                d = _caja_ruptura(v, caja)
                if not d:
                    continue
            elif (m5 or {}).get(t):
                d, conf = _caja_sale_m5(m5[t], caja)
            else:  # sin velas M5: con el cierre de la vela M15
                d = _caja_ruptura(v, caja, doble=False)
            del cajas[estrategia]
            if not d:
                continue
        limite = (t.replace(hour=16, minute=0) if estrategia == "apertura"
                  else (t + timedelta(days=1)).replace(hour=8, minute=0))
        entrada = conf["c"]
        op = {"estrategia": estrategia, "dir": d, "t": conf["t"], "fin": _caja_fin(conf), "entrada": entrada,
              "segunda": not primera, "caja_h": caja["h"], "caja_l": caja["l"], "res": {}}
        stops = {"sin stop": None,
                 "0,2 %": entrada * (1 - d * CAJA_SL_PCT / 100),
                 "caja": caja["l"] if d > 0 else caja["h"]}
        for nombre in CAJA_STOPS:
            salida = _caja_salida(velas, i, d, limite, stops[nombre], m5, entrada)
            if salida:
                j, precio, motivo = salida
                op["res"][nombre] = {"motivo": motivo, "t_salida": velas[j]["t"],
                                     "puntos": (precio - entrada) * d, "riesgo": abs(entrada - stops[nombre]) if stops[nombre] else None}
        if CAJA_STOPS[0] in op["res"]:
            op.update(op["res"][CAJA_STOPS[0]])
        ops.append(op)
    return ops


def _caja_hora_grafico(t):
    """Hora en el grafico del usuario (NY + 7 h)."""
    return (t + timedelta(hours=CAJA_HORAS_GRAFICO_SOBRE_NY)).strftime("%H:%M")


def _fecha_grafico(t):
    """Fecha en la hora del grafico del usuario (NY + 7 h)."""
    return (t + timedelta(hours=CAJA_HORAS_GRAFICO_SOBRE_NY)).date().isoformat()


def _fecha_registro(op):
    """Fecha con la que el usuario apunta la operacion: la apertura, su dia; la noche,
    el dia de trading siguiente a la caja (la del viernes cuenta el lunes)."""
    if op["estrategia"] == "apertura":
        return op["t"].date().isoformat()
    dia = op["t"].date() + timedelta(days=1)
    while dia.weekday() >= 5:
        dia += timedelta(days=1)
    return dia.isoformat()


def _orden_fecha(linea):
    """Ordena las lineas del detalle por su fecha (MmmDD/AA tras el icono)."""
    m = re.search(r"\*\*(\w{3})(\d{2})/(\d{2})\*\*", linea)
    return (m.group(3), MESES_CORTOS.index(m.group(1)), m.group(2)) if m else ("", 0, "")


def _miles(x):
    return f"{x:,.0f}".replace(",", ".")


def _trozos(lineas, maximo=3900):
    trozo, largo = [], 0
    for linea in lineas:
        if trozo and largo + len(linea) + 1 > maximo:
            yield trozo
            trozo, largo = [], 0
        trozo.append(linea)
        largo += len(linea) + 1
    if trozo:
        yield trozo


def _dia_mes(fecha):
    """'2026-11-25' -> '25/11'."""
    return f"{fecha[8:10]}/{fecha[5:7]}"


def _caja_simular_periodo():
    """(velas, ops) de la regla de la caja con los ultimos 60 dias del NQ; si no hay datos, un embed de error."""
    try:
        velas = _velas_caja()
    except Exception as e:
        return discord.Embed(title="📦🌙 Caja USTEC -- sin datos",
                              description=f"No se pudieron descargar las velas del futuro NQ de Yahoo "
                                          f"Finance: {_sin_secretos(e)}", color=0xE24B4A)
    if len(velas) < 200:
        return discord.Embed(title="📦🌙 Caja USTEC -- sin datos",
                              description=f"Yahoo Finance solo devolvio {len(velas)} velas M15 del NQ.",
                              color=0xE24B4A)
    m5 = {}
    try:
        for sub in _velas_caja(minutos=5):
            inicio = sub["t"] - timedelta(minutes=sub["t"].minute % 15)
            m5.setdefault(inicio, []).append(sub)
    except Exception as e:
        print(f"!caja_test: sin velas M5 ({_sin_secretos(e)}); los empates stop/TP cuentan como stop.")
    return velas, caja_simular(velas, m5)


def generar_estadistica_caja():
    """Embed del boton 📦 Caja (2026-12-28): operaciones, ganadoras, en perdida, acierto y dinero
    de la regla (sin stop, TP 70) en los ultimos 60 dias, por caja y en total."""
    datos = _caja_simular_periodo()
    if isinstance(datos, discord.Embed):
        return datos
    velas, ops = datos
    cerradas = [o for o in ops if "puntos" in o]
    abiertas = len(ops) - len(cerradas)
    lineas = []
    for nombre, icono, grupo in (("Tarde", "📦", [o for o in cerradas if o["estrategia"] == "apertura"]),
                                 ("Noche", "🌙", [o for o in cerradas if o["estrategia"] == "noche"]),
                                 ("Total", "📊", cerradas)):
        if not grupo:
            lineas += [f"{icono} **{nombre}**: sin operaciones", ""]
            continue
        g = sum(o["puntos"] > 0 for o in grupo)
        pts = sum(o["puntos"] for o in grupo)
        lineas += [f"{icono} **{nombre}**",
                   f"{len(grupo)} operaciones · ✅ {g} ganadoras · ❌ {len(grupo) - g} en pérdida",
                   f"Acierto **{g / len(grupo) * 100:.0f} %** · **{_caja_eur(pts)}** "
                   f"({f'{pts:+,.0f}'.replace(',', '.')} pts)", ""]
    if abiertas:
        lineas.append(f"⏳ {abiertas} abierta (no cuenta todavía)")
    embed = discord.Embed(
        title=f"📦🌙 Caja USTEC — estadística ({_dia_mes(_fecha_grafico(velas[0]['t']))} a "
              f"{_dia_mes(_fecha_grafico(velas[-1]['t']))})",
        description="\n".join(lineas).strip(), color=COLOR_USTEC)
    embed.set_footer(text=f"Regla sin stop, TP {CAJA_TP_PUNTOS} pts · NQ de Yahoo · € con {_lote_txt(_caja_lote()[0])} "
                          f"lotes · detalle: !caja_test · Hora Madrid: {hora_madrid()}")
    return embed


def generar_reporte_caja():
    """Embed del comando !caja_test (2026-12-28, un solo mensaje): resumen de la regla (sin stop,
    TP 70) simulada con el NQ, una fila por semana (lun -> vie), los cierres sin TP y la comparacion
    con las operaciones del usuario."""
    datos = _caja_simular_periodo()
    if isinstance(datos, discord.Embed):
        return [datos]
    velas, ops = datos
    try:
        filas, _ = _leer_operaciones_ustec()
    except Exception:
        filas = []
    tuyas = {}
    for fila in filas:
        clave = ((fila.get("fecha") or "").strip(), (fila.get("estrategia") or "").strip())
        d = tuyas.setdefault(clave, {"lados": set(), "eur": 0.0})
        d["lados"].add((fila.get("lado") or "").strip())
        d["eur"] += _num(fila.get("eur"), 0.0)

    iconos = {"apertura": "📦", "noche": "🌙"}
    inicio = _fecha_grafico(velas[0]["t"])
    fin = _fecha_grafico(velas[-1]["t"])
    por_dia, sin_tp, coinciden, distintas, comparadas = {}, [], 0, [], set()
    for op in ops:
        fecha = _fecha_registro(op)
        if "puntos" not in op:
            marca = "⏳"
        elif op["motivo"] == "TP":
            marca = "✅"
        else:
            marca = "⏹️"
            sin_tp.append((fecha, op))
        por_dia[(fecha, op["estrategia"])] = marca
        tuya = tuyas.get((fecha, op["estrategia"]))
        if tuya:
            comparadas.add((fecha, op["estrategia"]))
            if ("compra" if op["dir"] > 0 else "venta") in tuya["lados"]:
                coinciden += 1
            else:
                distintas.append(f"{iconos[op['estrategia']]} {_dia_mes(fecha)}")
    # la noche del primer dia es de una caja anterior a los datos: no cuenta
    sin_senal = sorted(k for k in tuyas if k not in comparadas and inicio <= k[0] <= fin
                       and not (k[1] == "noche" and k[0] == inicio))

    lineas = []
    total_ops = total_tp = 0
    total_pts = 0.0
    for estrategia in ("apertura", "noche"):
        grupo = [o for o in ops if o["estrategia"] == estrategia and "puntos" in o]
        abiertas = sum(1 for o in ops if o["estrategia"] == estrategia and "puntos" not in o)
        tp = sum(o["motivo"] == "TP" for o in grupo)
        pts = sum(o["puntos"] for o in grupo)
        total_ops, total_tp, total_pts = total_ops + len(grupo), total_tp + tp, total_pts + pts
        lineas.append(f"{iconos[estrategia]} **{len(grupo)} ops** · ✅ {tp} · ⏹️ {len(grupo) - tp} · "
                      f"**{pts:+.0f} pts** (≈ {_caja_eur(pts)})" + (f" · ⏳ {abiertas} abierta" if abiertas else ""))
    if total_ops:
        lineas.append(f"**Total {total_ops} · {total_tp / total_ops * 100:.0f} % · {total_pts:+.0f} pts "
                      f"(≈ {_caja_eur(total_pts)})**")

    lineas += ["", "**Semana a semana** (lun → vie)"]
    lunes = date.fromisoformat(inicio)
    lunes -= timedelta(days=lunes.weekday())
    ultimo = date.fromisoformat(fin)
    while lunes <= ultimo:
        dias = [(lunes + timedelta(days=k)).isoformat() for k in range(5)]
        fila = " · ".join(f"{iconos[e]} " + "".join(por_dia.get((dia, e), "➖") for dia in dias)
                          for e in ("apertura", "noche"))
        lineas.append(f"`{_dia_mes(dias[0])}` {fila}")
        lunes += timedelta(days=7)

    if sin_tp:
        lineas += ["", "**⏹️ Cierres sin TP**"]
        lineas.append(" · ".join(
            f"{iconos[o['estrategia']]} {_dia_mes(f)} {'BUY' if o['dir'] > 0 else 'SELL'} "
            f"{_caja_hora_grafico(o['fin'])} {o['puntos']:+,.0f}".replace(",", ".").replace("-", "−")
            for f, o in sorted(sin_tp, key=lambda x: x[0])))

    lineas += ["", "**👤 Tú**",
               f"{len(comparadas)} días con señal · {coinciden} en la misma dirección"
               + (f" · distinta: {', '.join(distintas)}" if distintas else "")]
    if sin_senal:
        lineas.append("Sin señal del bot: " + " · ".join(f"{iconos.get(e, e)} {_dia_mes(f)}" for f, e in sin_senal))

    embed = discord.Embed(title=f"📦🌙 Caja USTEC — {_dia_mes(inicio)} a {_dia_mes(fin)} (sin stop, TP {CAJA_TP_PUNTOS})",
                          description="\n".join(lineas)[:4096], color=COLOR_USTEC)
    embed.set_footer(text=f"✅ TP · ⏹️ cierre sin TP · ➖ sin entrada · NQ de Yahoo, € con "
                          f"{_lote_txt(_caja_lote()[0])} lotes · Hora Madrid: {hora_madrid()}")
    return [embed]


# ---------------------------------------------------------------------------
# Avisos en vivo de la caja (2026-11-15), misma regla que !caja_test y con el
# formato que pidio el usuario: dia, caja, confirmacion (la vela cierra fuera
# de la caja), "doble" (mide el doble que la vela de la caja), entrada BUY/SELL
# y el calculo de los 70 pts; despues, si toca el TP o el stop (0,2 %) o el
# cierre forzado. Datos del futuro NQ (Yahoo): sus precios no son los de su
# USTEC, por eso los niveles van en puntos desde su entrada.
#   📦 un solo aviso a las 16:45 de su grafico (vela de las 16:30); cierre
#      forzado a las 23:00 de su grafico (16:00 NY).
#   🌙 caja de las 22:45 (15:45 NY) y un solo aviso a las 02:00 de su grafico con
#      la vela de la 01:45 (18:45 NY, 8.a vela tras la caja); la del viernes, con la del
#      domingo. Cierre forzado a las 15:00 de su grafico (08:00 NY).
# ---------------------------------------------------------------------------

CAJA_AVISOS_ACTIVO = True
CAJA_AVISOS_NOCHE_ACTIVO = True
CAJA_MAX_RETRASO_MIN = 20  # tras un reinicio no se avisa lo que paso hace mas
DIAS_SEMANA = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
_caja_vivo = {"fecha": None, "enviados": set(), "op": None}
_caja_noche = {"caja_t": None, "enviados": set(), "op": None}
# 🌙 2.o factor (2026-11-25): la 8.a vela (01:45) marca el sentido; aviso aparte, la regla no cambia.
_caja_noche8 = {"caja_t": None, "enviados": set(), "op": None}
# API de la app de iPhone (2026-11-23): ultimos avisos mandados de las cajas (en memoria; se
# vacia en cada redeploy) y el resumen de cada caja que se sirve en /api/caja/hoy.
_caja_avisos_api = deque(maxlen=100)
_caja_api_lock = threading.Lock()

# Memoria de las cajas entre redeploys (2026-12-06, opcion A del usuario): el estado de las tres cajas
# (📦, 🌙 y 2.o factor: caja, avisos ya mandados, operacion abierta y resultado) y los ultimos avisos de
# la app se guardan en ARCHIVO_ESTADO_CAJAS, que va al mensaje fijado de respaldo de Discord. Al
# arrancar se recupera: sigue las operaciones abiertas (TP / cierre) y no repite avisos.
ARCHIVO_ESTADO_CAJAS = os.environ.get("ARCHIVO_ESTADO_CAJAS", "cajas_estado.json")
_cajas_guardado = {"texto": None}


def _a_json(x):
    if isinstance(x, datetime):
        return {"__dt": x.isoformat()}
    if isinstance(x, date):
        return {"__d": x.isoformat()}
    if isinstance(x, set):
        return {"__set": sorted(x)}
    if isinstance(x, dict):
        return {k: _a_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_a_json(v) for v in x]
    return x


def _de_json(x):
    if isinstance(x, dict):
        if "__dt" in x:
            return datetime.fromisoformat(x["__dt"]).astimezone(NUEVA_YORK_TZ)
        if "__d" in x:
            return date.fromisoformat(x["__d"])
        if "__set" in x:
            return set(x["__set"])
        return {k: _de_json(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_de_json(v) for v in x]
    return x


def _guardar_estado_cajas():
    """Guarda el estado de las cajas si cambio. Devuelve True si se escribio."""
    with _caja_api_lock:
        avisos = list(_caja_avisos_api)
    datos = {"apertura": _caja_vivo, "noche": _caja_noche, "noche8": _caja_noche8, "avisos": avisos}
    texto = json.dumps(_a_json(datos), ensure_ascii=False, sort_keys=True)
    if texto == _cajas_guardado["texto"]:
        return False
    try:
        _escribir_atomico(ARCHIVO_ESTADO_CAJAS, lambda f: f.write(texto))
        _cajas_guardado["texto"] = texto
        return True
    except Exception as e:
        print(f"Caja USTEC: no se pudo guardar el estado ({e})")
        return False


def _cargar_estado_cajas():
    """Al arrancar: recupera el estado de las cajas (del disco o del respaldo de Discord)."""
    if not os.path.isfile(ARCHIVO_ESTADO_CAJAS):
        return
    try:
        with open(ARCHIVO_ESTADO_CAJAS, "r", encoding="utf-8") as f:
            texto = f.read()
        datos = _de_json(json.loads(texto))
        for clave, estado in (("apertura", _caja_vivo), ("noche", _caja_noche), ("noche8", _caja_noche8)):
            if isinstance(datos.get(clave), dict):
                estado.clear()
                estado.update(datos[clave])
                estado["enviados"] = set(estado.get("enviados") or ())
        with _caja_api_lock:
            _caja_avisos_api.clear()
            _caja_avisos_api.extend(datos.get("avisos") or [])
        _cajas_guardado["texto"] = texto
        abiertas = [n for n, e in (("📦", _caja_vivo), ("🌙", _caja_noche), ("🌙🧭", _caja_noche8))
                    if e.get("op") is not None and "fin" not in e.get("enviados", ())]
        print(f"Caja USTEC: estado recuperado ({len(_caja_avisos_api)} avisos"
              + (f"; operaciones abiertas: {' '.join(abiertas)}" if abiertas else "") + ").")
    except Exception as e:
        print(f"Caja USTEC: no se pudo recuperar el estado ({e})")


def _caja_avisar(estado, clave, cierre, ahora, titulo, texto, color=COLOR_USTEC):
    """Manda un aviso una sola vez, y no si su vela cerro hace demasiado (tras un reinicio)."""
    if clave in estado["enviados"]:
        return
    estado["enviados"].add(clave)
    if ahora - cierre > timedelta(minutes=CAJA_MAX_RETRASO_MIN):
        print(f"Caja USTEC: aviso '{clave}' de hace mas de {CAJA_MAX_RETRASO_MIN} min -- no se manda.")
        return
    enviar_discord(titulo, texto, color=color)
    with _caja_api_lock:
        _caja_avisos_api.append({"caja": "apertura" if estado is _caja_vivo else "noche", "clave": clave,
                                 "titulo": titulo, "texto": texto, "color": color, "hora": ahora.isoformat()})


def _caja_fin(v):
    return v["t"] + timedelta(minutes=v.get("min", 15))


def _caja_inicio_m15(t):
    return t - timedelta(minutes=t.minute % 15)


def _caja_lote():
    """(lote, saldo) de la prueba 2.0: 0,3 lotes hasta que la cuenta llegue a 600 €, luego
    0,5. Lee el registro como mucho cada 10 min; si falla, usa el ultimo valor."""
    c = _caja_lote_cache
    ahora = datetime.now(NUEVA_YORK_TZ)
    if c["t"] is None or ahora - c["t"] > timedelta(minutes=10):
        c["t"] = ahora
        try:
            filas, _ = _leer_operaciones_ustec()
            saldo = CAJA_CUENTA_INICIAL + sum(_num(f.get("eur"), 0) or 0 for f in filas
                                              if (f.get("prueba") or "").strip() == "2.0")
            c["saldo"] = saldo
            c["lote"] = CAJA_LOTE if saldo >= CAJA_CUENTA_CAMBIO else CAJA_LOTE_INICIAL
        except Exception as e:
            print(f"Caja USTEC: no se pudo calcular el lote ({_sin_secretos(e)})")
    return c["lote"], c["saldo"]


def _lote_txt(lote):
    return str(lote).replace(".", ",")


def _caja_eur(pts):
    return _eur(pts * CAJA_EUR_PUNTO_LOTE * _caja_lote()[0])


def _precio(x):
    """Precio con formato español: 27356.75 -> 27.356,75."""
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _caja_aviso_caja(estado, ahora, icono, cabecera, nombre_caja, rango, h1, h2, h3_color=None):
    """Aviso corto de que la caja ya esta marcada (2026-12-06: avisos cortos)."""
    _caja_avisar(estado, "caja", ahora, ahora, f"{icono} Caja {nombre_caja} · {cabecera}",
                 f"{rango:.0f} pts · la vela de las {h1} tiene que cerrar fuera y medir ≥ "
                 f"{CAJA_CUERPO_MULT * rango:.0f}", color=0x95A5A6)


CAJA_MOSTRAR_CUENTA = False  # linea "💰 Cuenta" del aviso: apagada al cerrar la prueba 2.0 (2026-12-02)


def _caja_aviso_entrada(estado, ahora, icono, cabecera, op, nombre_caja, rango, texto_limite=""):
    """Aviso de entrada corto (2026-12-06): titulo con lado y hora; motivo en una linea; "entra ya
    a mercado" (lo que manda es entrar al momento) y la referencia del NQ (entrada -> TP)."""
    d, v = op["dir"], op["vela"]
    lado = "BUY" if d > 0 else "SELL"
    hora = _caja_hora_grafico(_caja_fin(v))
    entrada, tp = v["c"], v["c"] + d * CAJA_TP_PUNTOS
    lado_caja = "por encima de" if d > 0 else "por debajo de"
    if op.get("bos") is not None:
        tipo, motivo = " · 2.º factor", (f"Rompe el último {'máximo' if d > 0 else 'mínimo'} ({_precio(op['bos'])}) "
                                          f"· {op['regla']} · decides tú")
    elif op.get("ocho"):
        tipo = " · 2.º factor"
        motivo = (f"La 8.ª vela (01:45) cerró {lado_caja} la caja" if v["t"] == op["v8"]["t"] else
                  f"La 8.ª vela marcó {lado}; la de las {_caja_hora_grafico(v['t'])} cerró {lado_caja} la caja") \
            + f" · {op['regla']} · decides tú"
    elif op.get("decisiva"):
        tipo = " · regla"
        motivo = (f"Vela decisiva {_caja_hora_grafico(v['t'])}: {'verde' if d > 0 else 'roja'}, "
                  f"{v['h'] - v['l']:.0f} pts, {lado_caja} la caja")
    elif op.get("segunda"):
        tipo = ""
        motivo = f"Salió {lado_caja} la caja (vela de las {_caja_hora_grafico(_caja_inicio_m15(v['t']))})"
    else:
        tipo = ""
        motivo = (f"La vela de las {_caja_hora_grafico(v['t'])} cerró {lado_caja} la caja y midió "
                  f"{v['h'] - v['l']:.0f} pts (el doble)")
    cierre = texto_limite.replace("a las ", "").replace(" de tu gráfico", "")
    sl_pts = entrada * CAJA_SL_PCT / 100
    _caja_avisar(estado, "entrada", _caja_fin(v), ahora, f"{icono}{'🟢' if d > 0 else '🔴'} {lado} · {hora}{tipo}",
                 f"{motivo}\n"
                 f"⚡ **Entra ya a mercado** · TP {'+' if d > 0 else '−'}{CAJA_TP_PUNTOS} pts desde tu entrada "
                 f"(≈ {_caja_eur(CAJA_TP_PUNTOS).lstrip('+')})\n"
                 f"Ref. NQ: {_precio(entrada)} → {_precio(tp)} · "
                 + (f"stop {'−' if d > 0 else '+'}{sl_pts:.0f} pts" if CAJA_CON_STOP else "sin stop")
                 + f" · cierre {cierre}"
                 + ((f"\n💰 Cuenta ≈ {_caja_lote()[1]:.0f} € · lote {_lote_txt(_caja_lote()[0])}")
                    if CAJA_MOSTRAR_CUENTA else ""),
                 color=0x2ECC71 if d > 0 else 0xE74C3C)


def _caja_decidir(estado, ahora, icono, cabecera, nombre_caja, caja, v1, v2, que_no, por_color=False):
    """Decide la entrada: la 1.a vela (16:30 / 01:45) si cierra fuera y mide el doble; si
    no, avisa y, dentro de la 2.a (16:45 / 02:00), entra en cuanto una vela M5 cierra fuera
    de la caja, en ese sentido; con por_color (🌙), en el sentido de la 2.a vela al cerrar.
    Devuelve la operacion o None."""
    if estado["op"] is not None or v1 is None:
        return estado["op"]
    rango, h1, h2 = caja["h"] - caja["l"], _caja_hora_grafico(v1["t"]), _caja_hora_grafico(_caja_fin(v1))
    if d := _caja_ruptura(v1, caja):
        estado["op"] = {"dir": d, "vela": v1}
        return estado["op"]
    _caja_avisar(estado, "espera", _caja_fin(v1), ahora, f"{icono}⏳ {h1} no confirma",
                 (f"Entro en el sentido de la vela de las {h2} al cerrar" if por_color else
                  f"Espero que salga de la caja en la vela de las {h2} (M5 ≥ {CAJA_MARGEN_M5} pts fuera)"),
                 color=0xD4A017)
    if por_color:  # 🌙: el sentido de la 2.a vela, a su cierre
        if v2 is None:
            return None
        if d := _caja_color(v2):
            estado["op"] = {"dir": d, "vela": v2, "segunda": True, "color": True}
            return estado["op"]
        _caja_avisar(estado, "fin", _caja_fin(v2), ahora, f"{icono}➖ {que_no.capitalize()}",
                     f"La vela de las {h2} cerró igual que abrió", color=0x95A5A6)
        return None
    try:
        subs = [x for x in _velas_caja(rango="1d", minutos=5)
                if _caja_fin(v1) <= x["t"] < _caja_fin(v1) + timedelta(minutes=15)]
    except Exception as e:
        print(f"Caja USTEC: sin velas M5 del NQ ({_sin_secretos(e)})")
        subs = []
    d, sub = _caja_sale_m5(subs, caja)
    if d:
        estado["op"] = {"dir": d, "vela": sub, "segunda": True}
        return estado["op"]
    if v2 is not None:
        _caja_avisar(estado, "fin", _caja_fin(v2), ahora, f"{icono}➖ {que_no.capitalize()}",
                     f"Ni la {h1} confirmó ni la vela de las {h2} salió de la caja", color=0x95A5A6)
    return None


def _caja_seguir(estado, ahora, icono, velas, op, limite, texto_cierre):
    """Avisa cuando la operacion toca el TP o el stop, o se cierra en el limite."""
    d, entrada = op["dir"], op["vela"]["c"]
    lado, hora = ("BUY" if d > 0 else "SELL"), _caja_hora_grafico(_caja_fin(op["vela"]))
    sl_pts = entrada * CAJA_SL_PCT / 100
    sl, tp = (entrada - d * sl_pts if CAJA_CON_STOP else None), entrada + d * CAJA_TP_PUNTOS
    for v in velas:
        if v["t"] <= op["vela"]["t"]:
            continue
        if v["t"] >= limite:  # hueco (fin de semana): se cierra a la apertura
            pts = (v["o"] - entrada) * d
            estado["resultado"] = {"motivo": "CIERRE", "puntos": pts, "hora": v["t"]}
            _caja_avisar(estado, "fin", v["t"], ahora, f"{icono}⏹️ Cierre {texto_cierre}",
                         f"{lado} de las {hora} · {_precio(entrada)} → {_precio(v['o'])} · "
                         f"{pts:+.0f} pts ≈ {_caja_eur(pts)}", color=0xE67E22)
            return
        toca_sl, toca_tp = _caja_toca(v, d, sl, tp)
        if toca_sl and toca_tp:  # los dos en la misma vela: mira sus velas M5; si no se sabe, stop
            try:
                subs = [x for x in _velas_caja(rango="5d", minutos=5) if v["t"] <= x["t"] < _caja_fin(v)]
            except Exception:
                subs = []
            for sub in subs:
                sub_sl, sub_tp = _caja_toca(sub, d, sl, tp)
                if sub_sl or sub_tp:
                    toca_sl = sub_sl
                    break
        if toca_sl:
            estado["resultado"] = {"motivo": "SL", "puntos": -sl_pts, "hora": _caja_fin(v)}
            _caja_avisar(estado, "fin", _caja_fin(v), ahora, f"{icono}❌ Stop −{sl_pts:.0f}",
                         f"{lado} de las {hora} · {_precio(entrada)} → {_precio(sl)} · ≈ {_caja_eur(-sl_pts)}",
                         color=0xE74C3C)
            return
        if toca_tp:
            estado["resultado"] = {"motivo": "TP", "puntos": float(CAJA_TP_PUNTOS), "hora": _caja_fin(v)}
            _caja_avisar(estado, "fin", _caja_fin(v), ahora, f"{icono}✅ TP +{CAJA_TP_PUNTOS} · {lado} {hora}",
                         f"{_precio(entrada)} → {_precio(tp)} · ≈ {_caja_eur(CAJA_TP_PUNTOS)} · "
                         f"cierra si no tenías el TP puesto", color=0x2ECC71)
            return
        if _caja_fin(v) >= limite:
            pts = (v["c"] - entrada) * d
            estado["resultado"] = {"motivo": "CIERRE", "puntos": pts, "hora": _caja_fin(v)}
            _caja_avisar(estado, "fin", _caja_fin(v), ahora, f"{icono}⏹️ Cierre {texto_cierre}",
                         f"{lado} de las {hora} · {_precio(entrada)} → {_precio(v['c'])} · "
                         f"{pts:+.0f} pts ≈ {_caja_eur(pts)}", color=0xE67E22)
            return


def revisar_caja_apertura(ahora=None):
    """Avisos de la caja 📦 de hoy: entrada a las 16:45 de su grafico (vela de las 16:30) y resultado."""
    ahora = ahora or datetime.now(NUEVA_YORK_TZ)
    minuto = ahora.hour * 60 + ahora.minute
    if not CAJA_AVISOS_ACTIVO or ahora.weekday() >= 5 or not 8 * 60 + 15 <= minuto <= 16 * 60 + 20:
        return
    estado = _caja_vivo
    if estado["fecha"] != ahora.date():
        estado.update(fecha=ahora.date(), enviados=set(), op=None, caja=None, resultado=None)
    if "fin" in estado["enviados"] or (minuto < 9 * 60 + 45 and "caja" in estado["enviados"]):
        return
    # Tras la confirmacion (09:45 NY) solo hace falta seguir la operacion, cada 5 min.
    if minuto > 10 * 60 + 5 and (estado["op"] is None or minuto % 5):
        return
    try:
        velas = [v for v in _velas_caja(rango="1d") if v["t"].date() == ahora.date()]
    except Exception as e:
        print(f"Caja USTEC: sin velas del NQ ({_sin_secretos(e)})")
        return
    por_minuto = {v["t"].hour * 60 + v["t"].minute: v for v in velas}
    caja_v = por_minuto.get(8 * 60)
    v1, v2 = por_minuto.get(9 * 60 + 30), por_minuto.get(9 * 60 + 45)
    if caja_v is None:
        return
    caja = {"h": caja_v["h"], "l": caja_v["l"]}
    rango = caja["h"] - caja["l"]
    dia = f"{DIAS_SEMANA[ahora.weekday()]} {ahora.strftime('%d/%m')}"
    estado.update(caja=caja, cabecera=dia)
    _caja_aviso_caja(estado, ahora, "📦", dia, "15:00", rango, "16:30", "16:45")
    if _caja_decidir(estado, ahora, "📦", dia, "15:00", caja, v1, v2, "hoy no hay entrada") is None:
        return
    _caja_aviso_entrada(estado, ahora, "📦", dia, estado["op"], "15:00", rango, "a las 23:00 de tu gráfico")
    _caja_seguir(estado, ahora, "📦", velas, estado["op"], ahora.replace(hour=16, minute=0, second=0, microsecond=0),
                 "23:00")


# Aviso de factores de las 17:15 de su grafico (2026-12-30, decision del usuario): al cerrar la 9.a vela
# (la de las 17:00 = 10:00 NY, contando la de la caja como la 1.a) sale un aviso aparte con el sentido que
# marca su COLOR (el factor que manda) y los otros dos factores: la vela de las 16:30 (fuera de la caja y
# el doble) y la mayor vela que rompio la caja antes de las 17:00 (y mide al menos lo que la caja). Solo
# informa: la entrada de las 16:45 no cambia y no se sigue un TP aparte. Sale todos los dias laborables.
CAJA_FACTORES_ACTIVO = True


def _caja_factores(velas_dia):
    """(sentido de la 9.a por su color, vela de las 16:30, mayor ruptura, vela 9) con las velas M15 de un dia
    en hora NY; cada factor es +1 (BUY), -1 (SELL) o 0 (no marca). None si faltan velas."""
    por_minuto = {v["t"].hour * 60 + v["t"].minute: v for v in velas_dia}
    caja_v, v7, v9 = por_minuto.get(8 * 60), por_minuto.get(9 * 60 + 30), por_minuto.get(10 * 60)
    if not (caja_v and v7 and v9):
        return None
    alto, bajo = caja_v["h"], caja_v["l"]
    rango = alto - bajo

    def lado(v):
        return 1 if v["c"] > alto else (-1 if v["c"] < bajo else 0)

    f9 = 1 if v9["c"] > v9["o"] else -1
    f1 = lado(v7) if v7["h"] - v7["l"] >= 2 * rango else 0
    rupturas = [v for m, v in por_minuto.items() if 8 * 60 < m < 10 * 60 and lado(v) and v["h"] - v["l"] >= rango]
    fr = lado(max(rupturas, key=lambda v: v["h"] - v["l"])) if rupturas else 0
    return f9, f1, fr, v9


def revisar_caja_factores(ahora=None):
    """Aviso de las 17:15 de su grafico con los factores de la caja 📦 (ver CAJA_FACTORES_ACTIVO)."""
    ahora = ahora or datetime.now(NUEVA_YORK_TZ)
    minuto = ahora.hour * 60 + ahora.minute
    if not CAJA_FACTORES_ACTIVO or ahora.weekday() >= 5 or not 10 * 60 + 15 <= minuto <= 10 * 60 + 40:
        return
    estado = _caja_vivo
    if estado["fecha"] != ahora.date():
        estado.update(fecha=ahora.date(), enviados=set(), op=None, caja=None, resultado=None)
    if "factores" in estado["enviados"]:
        return
    try:
        velas = [v for v in _velas_caja(rango="1d") if v["t"].date() == ahora.date()]
    except Exception as e:
        print(f"Caja USTEC (factores): sin velas del NQ ({_sin_secretos(e)})")
        return
    factores = _caja_factores(velas)
    if factores is None:
        return
    f9, f1, fr, v9 = factores
    punto = {1: "🟢", -1: "🔴", 0: "➖"}
    otros = [f for f in (f1, fr) if f]
    if any(f == -f9 for f in otros):
        resumen = "manda la 9.ª"
    elif len(otros) == 2:
        resumen = "todo a favor"
    elif otros:
        resumen = "a favor"
    else:
        resumen = "solo la 9.ª"
    titulo = f"📦{punto[f9]} {'BUY' if f9 > 0 else 'SELL'} · 17:15 · vela 9"
    texto = (f"{punto[f9]} 9.ª · {punto[f1]} 16:30 · {punto[fr]} ruptura → **{resumen}**\n"
             f"Decides tú · TP {CAJA_TP_PUNTOS} pts desde tu entrada")
    _caja_avisar(estado, "factores", _caja_fin(v9), ahora, titulo, texto, color=0x2ECC71 if f9 > 0 else 0xE74C3C)


def _caja_aviso_noche_caja(estado, ahora, cabecera, rango):
    """Aviso corto de la caja 🌙 (2026-12-06)."""
    _caja_avisar(estado, "caja", ahora, ahora, f"🌙 Caja 22:45 · {cabecera}",
                 f"{rango:.0f} pts · vela decisiva ≥ {CAJA_DECISIVA_MULT * rango:.0f} pts entre la 01:45 y las 05:00",
                 color=0x95A5A6)


def _caja_decidir_noche(estado, ahora, cabecera, caja, velas, t_vela):
    """🌙: la primera vela decisiva (_caja_decisiva) entre la 01:45 y las 05:00 de su grafico.
    Avisa "⏳ espero" si la de la 01:45 no lo es y "no hay entrada" a las 05:00."""
    if estado["op"] is not None:
        return estado["op"]
    fin = t_vela + CAJA_NOCHE_VENTANA
    ventana = [v for v in velas if t_vela <= v["t"] < fin]
    rango = caja["h"] - caja["l"]
    for v in ventana:
        if d := _caja_decisiva(v, caja):
            estado["op"] = {"dir": d, "vela": v, "segunda": v["t"] != t_vela, "decisiva": True}
            return estado["op"]
    if ventana and ventana[0]["t"] == t_vela:
        # Un solo aviso a las 02:00: la regla aun sin vela decisiva y lo que marca la 8.a vela (2.o factor).
        v8 = ventana[0]
        d8 = _caja_color(v8)
        fuera = d8 and (v8["c"] > caja["h"] if d8 > 0 else v8["c"] < caja["l"])
        factor = (f"2.º factor: la 8.ª vela marca {'BUY' if d8 > 0 else 'SELL'} y cierra fuera → aviso aparte" if fuera
                  else f"2.º factor: la 8.ª vela marca {'BUY' if d8 > 0 else 'SELL'} → espero confirmación o ruptura"
                  if d8 else "2.º factor: la 8.ª vela no marca sentido → espero una ruptura")
        if _caja_noche8.get("op") is not None and _caja_noche8.get("caja_t") == estado.get("caja_t"):
            factor = "2.º factor: ya avisado"
        _caja_avisar(estado, "espera", _caja_fin(v8), ahora, "🌙⏳ 02:00 · aún sin vela decisiva", factor,
                     color=0xD4A017)
    if ventana and _caja_fin(ventana[-1]) >= fin:
        con_factor = _caja_noche8.get("op") is not None and _caja_noche8.get("caja_t") == estado.get("caja_t")
        _caja_avisar(estado, "fin", fin, ahora, "🌙➖ Regla: sin entrada esta noche" if con_factor else
                     "🌙➖ Sin entrada esta noche",
                     "Ninguna vela decisiva entre la 01:45 y las 05:00"
                     + (" · la del 2.º factor sigue su curso" if con_factor else ""), color=0x95A5A6)
    return None


CAJA_SWING_VECINAS = 1  # ruptura de estructura: maximo/minimo mas alto/bajo que sus vecinas (2026-12-03)


def _caja_ultimos_swings(velas, n=CAJA_SWING_VECINAS):
    """Para cada vela i, (ultimo maximo, ultimo minimo) confirmados ANTES de ella: una vela cuyo
    maximo (minimo) supera a sus n vecinas de cada lado, confirmada al cerrar la n.a siguiente."""
    res, h, l = [], None, None
    for i in range(len(velas)):
        res.append((h, l))
        k = i - n
        if k >= n:
            vec = [velas[k + j] for j in range(-n, n + 1) if j]
            if all(velas[k]["h"] > x["h"] for x in vec):
                h = velas[k]["h"]
            if all(velas[k]["l"] < x["l"] for x in vec):
                l = velas[k]["l"]
    return res


def _caja_decidir_ocho(estado, ahora, cabecera, caja, velas, t_vela):
    """🌙 2.o factor (2026-11-25, el usuario: "la octava determina mucho, es la que nos dirige; si
    no te convence, deja que fluya y espera un cierre de confirmacion en el mismo sentido"): el
    sentido lo marca la vela de la 01:45 (su color, o su lado si es decisiva) y la entrada es la
    primera vela de ese color que cierra fuera de la caja por ese lado, sin minimo de tamano,
    hasta las 05:00. Solo es un aviso aparte: la regla de la vela decisiva no cambia.
    2026-12-03 ("o una ruptura de estructura": romper el ultimo maximo o minimo): tambien entra la
    primera vela que CIERRA por encima del ultimo maximo o por debajo del ultimo minimo de la noche
    (desde la vela de la caja; _caja_ultimos_swings), en el sentido de la ruptura, sea cual sea el
    de la 8.a vela. Lo que llegue antes; si coinciden en la misma vela, manda el cierre fuera de la caja."""
    if estado["op"] is not None:
        return estado["op"]
    fin = t_vela + CAJA_NOCHE_VENTANA
    ventana = [v for v in velas if t_vela <= v["t"] < fin]
    if not ventana or ventana[0]["t"] != t_vela:
        return None
    v8 = ventana[0]
    d8 = _caja_decisiva(v8, caja) or _caja_color(v8)
    noche = [v for v in velas if estado["caja_t"] <= v["t"] < fin]
    swings = dict(zip((v["t"] for v in noche), _caja_ultimos_swings(noche)))
    for v in ventana:
        if d8 and _caja_color(v) == d8 and (v["c"] > caja["h"] if d8 > 0 else v["c"] < caja["l"]):
            estado["op"] = {"dir": d8, "vela": v, "v8": v8, "ocho": True}
            return estado["op"]
        sh, sl = swings.get(v["t"], (None, None))
        if sh is not None and v["c"] > sh or sl is not None and v["c"] < sl:
            d = 1 if sh is not None and v["c"] > sh else -1
            estado["op"] = {"dir": d, "vela": v, "v8": v8, "ocho": True, "bos": sh if d > 0 else sl}
            return estado["op"]
    # La espera del 2.o factor va dentro del aviso de las 02:00 de la regla (un solo mensaje).
    estado["enviados"].add("espera")
    if _caja_fin(ventana[-1]) >= fin:
        _caja_avisar(estado, "fin", fin, ahora, "🌙🧭➖ 2.º factor sin entrada",
                     "Ni confirmación ni ruptura entre la 01:45 y las 05:00", color=0x95A5A6)
    return None


def revisar_caja_noche(ahora=None):
    """Avisos de la caja 🌙: caja de las 22:45, la primera vela decisiva entre la 01:45 y las
    05:00 de su grafico y luego el resultado (cierre forzado a las 15:00 de su grafico)."""
    ahora = ahora or datetime.now(NUEVA_YORK_TZ)
    if not CAJA_AVISOS_NOCHE_ACTIVO or ahora.weekday() == 5:
        return
    minuto = ahora.hour * 60 + ahora.minute
    estado, est8 = _caja_noche, _caja_noche8
    if all(e["op"] is None or "fin" in e["enviados"] for e in (estado, est8)):
        # Sin operacion abierta: al cerrar la caja (16:00 NY) y, de 19:00 a 22:10 NY (02:00-05:10
        # de su grafico), justo despues de cerrar cada vela M15, buscando la vela decisiva.
        caja_lista = ahora.weekday() < 5 and 16 * 60 <= minuto <= 16 * 60 + 10
        decision = ahora.weekday() != 4 and 19 * 60 <= minuto <= 22 * 60 + 10 and minuto % 15 <= 6
        if not (caja_lista or decision):
            return
    elif minuto % 5:
        return
    try:
        velas = _velas_caja(rango="5d")
    except Exception as e:
        print(f"Caja USTEC (noche): sin velas del NQ ({_sin_secretos(e)})")
        return
    cajas = [v for v in velas if v["t"].hour == 15 and v["t"].minute == 45]
    if not cajas:
        return
    caja_v = cajas[-1]
    if estado["caja_t"] != caja_v["t"]:
        estado.update(caja_t=caja_v["t"], enviados=set(), op=None, caja=None, resultado=None)
    if est8["caja_t"] != caja_v["t"]:
        est8.update(caja_t=caja_v["t"], enviados=set(), op=None)
    caja = {"h": caja_v["h"], "l": caja_v["l"]}
    t_vela = _caja_noche_vela(caja_v["t"])
    noche = _fecha_registro({"estrategia": "noche", "t": caja_v["t"]})
    noche = datetime.strptime(noche, "%Y-%m-%d")
    cabecera = f"Noche del {DIAS_SEMANA[noche.weekday()].lower()} {noche.strftime('%d/%m')}"
    if caja_v["t"].weekday() == 4:
        cabecera += " (caja del viernes)"
    estado.update(caja=caja, cabecera=cabecera)
    if ahora < t_vela + timedelta(minutes=15):
        _caja_aviso_noche_caja(estado, ahora, cabecera, caja["h"] - caja["l"])
    rango = caja["h"] - caja["l"]
    if "fin" not in estado["enviados"] and _caja_decidir_noche(estado, ahora, cabecera, caja, velas, t_vela):
        op = estado["op"]
        _caja_aviso_entrada(estado, ahora, "🌙", cabecera, op, "22:45", rango, "a las 15:00 de tu gráfico")
        limite = (op["vela"]["t"] + timedelta(days=1)).replace(hour=8, minute=0)
        _caja_seguir(estado, ahora, "🌙", velas, op, limite, "15:00")
    if "fin" not in est8["enviados"] and _caja_decidir_ocho(est8, ahora, cabecera, caja, velas, t_vela):
        op8, op = est8["op"], estado["op"]
        if op is not None and op["vela"]["t"] == op8["vela"]["t"] and op["dir"] == op8["dir"]:
            est8["enviados"].update({"entrada", "fin"})  # misma vela y sentido: ya lo dice el aviso de la regla
            return
        op8["regla"] = ("la regla aún no entró" if op is None else
                        f"la regla dio {'BUY' if op['dir'] > 0 else 'SELL'} a las {_caja_hora_grafico(_caja_fin(op['vela']))}")
        _caja_aviso_entrada(est8, ahora, "🌙", cabecera, op8, "22:45", rango, "a las 15:00 de tu gráfico")
        limite = (op8["vela"]["t"] + timedelta(days=1)).replace(hour=8, minute=0)
        _caja_seguir(est8, ahora, "🌙🧭", velas, op8, limite, "15:00")

# ---------------------------------------------------------------------------
# API de la app de iPhone (repo ustec-caja-ios, 2026-11-23): solo lectura, con token
# (variable API_TOKEN; sin ella la API esta apagada). Contrato en ustec-caja-ios/docs/API.md.
# ---------------------------------------------------------------------------

def _iso(t):
    return t.isoformat() if isinstance(t, datetime) else t


def _caja_api_estado(nombre, estado, ahora):
    """Resumen de una caja para la API: esperando_caja / caja_marcada / sin_entrada / entrada / cerrada."""
    caja, op, resultado = estado.get("caja"), estado.get("op"), estado.get("resultado")
    vigente = (estado.get("fecha") == ahora.date() if nombre == "apertura"
               else estado.get("caja_t") is not None and ahora - estado["caja_t"] < timedelta(hours=40))
    if not vigente or caja is None:
        return {"caja": nombre, "estado": "esperando_caja", "cabecera": None, "maximo": None,
                "minimo": None, "rango_pts": None, "operacion": None}
    datos = {"caja": nombre, "cabecera": estado.get("cabecera"), "maximo": caja["h"], "minimo": caja["l"],
             "rango_pts": caja["h"] - caja["l"], "operacion": None}
    if op is None:
        datos["estado"] = "sin_entrada" if "fin" in estado["enviados"] else "caja_marcada"
        return datos
    d, entrada = op["dir"], op["vela"]["c"]
    datos["estado"] = "cerrada" if resultado else "entrada"
    datos["operacion"] = {
        "lado": "BUY" if d > 0 else "SELL", "entrada": entrada, "hora": _iso(_caja_fin(op["vela"])),
        "tp": entrada + d * CAJA_TP_PUNTOS, "segunda": bool(op.get("segunda")),
        "resultado": dict(resultado, hora=_iso(resultado["hora"])) if resultado else None,
    }
    return datos


def caja_api_hoy(ahora=None):
    ahora = ahora or datetime.now(NUEVA_YORK_TZ)
    lote, saldo = _caja_lote()
    return {
        "ahora": ahora.isoformat(),
        "cajas": [_caja_api_estado("apertura", _caja_vivo, ahora), _caja_api_estado("noche", _caja_noche, ahora)],
        "cuenta": {"saldo": saldo, "lote": lote, "tp_pts": CAJA_TP_PUNTOS,
                   "tp_eur": CAJA_TP_PUNTOS * CAJA_EUR_PUNTO_LOTE * lote, "con_stop": CAJA_CON_STOP},
    }


def caja_api_avisos():
    with _caja_api_lock:
        avisos = list(_caja_avisos_api)
    return {"avisos": avisos[::-1]}  # el mas reciente primero


def _api_autorizada(cabecera):
    token = os.environ.get("API_TOKEN", "")
    return bool(token) and hmac.compare_digest((cabecera or "").encode(), f"Bearer {token}".encode())


# --- Cliente de Discord (bot de verdad, no un webhook) ---
intents = discord.Intents.default()
intents.message_content = True  # necesario para leer comandos de texto como !stats
client = discord.Client(intents=intents)
_canal = None  # se rellena cuando el bot termina de conectarse (on_ready)


# ---------------------------------------------------------------------------
# UTILIDADES
# ---------------------------------------------------------------------------

def hora_madrid():
    return datetime.now(MADRID_TZ).strftime("%d/%m/%Y %H:%M:%S")


def en_pausa_fin_de_semana():
    """XAU/USD (como el resto del mercado) cierra el viernes en la noche y
    no vuelve a abrir hasta el domingo en la noche. En ese lapso no tiene
    sentido gastar consultas de las APIs -- no habria ningun dato nuevo."""
    ahora = datetime.now(MADRID_TZ)
    dia = ahora.weekday()  # lunes=0 ... domingo=6
    hora = ahora.hour
    if dia == 4 and hora >= 22:   # viernes desde las 22:00
        return True
    if dia == 5:                  # sabado, todo el dia
        return True
    if dia == 6 and hora < 12:    # domingo, hasta las 12:00 del mediodia
        return True
    return False


def enviar_discord(titulo, descripcion, color=0xF5A623):
    """Manda un embed al canal configurado, usando el bot (no un webhook).
    Le pega el boton de monitorear a CADA mensaje (no solo al inicial), asi
    la persona siempre tiene el boton a mano en la ultima alerta, sin tener
    que desplazarse hasta el mensaje de arranque.

    Se puede llamar tanto desde codigo sincrono (el chequeo automatico)
    como desde el propio bot -- run_coroutine_threadsafe se encarga de
    programarlo en el hilo correcto sin bloquear nada."""
    descripcion = _sin_secretos(descripcion)
    if _canal is None:
        print(f"[CANAL NO LISTO TODAVIA] {titulo}: {descripcion}")
        return
    embed = discord.Embed(title=titulo, description=descripcion, color=color)
    embed.set_footer(text=f"Hora Madrid: {hora_madrid()}")

    async def _enviar():
        # La vista se crea dentro del event loop de Discord, no en el hilo
        # de trabajo que llama a esta funcion.
        await _canal.send(embed=embed, view=VistaMonitor())

    def _al_terminar(futuro):
        # Sin esto, un fallo de canal.send() (permisos, 429...) se perdia en
        # silencio dentro del Future que nadie consultaba.
        if futuro.exception() is not None:
            print(f"Error enviando a Discord ({titulo}): {futuro.exception()}")

    try:
        asyncio.run_coroutine_threadsafe(_enviar(), client.loop).add_done_callback(_al_terminar)
    except Exception as e:
        print(f"Error enviando a Discord: {e}")


# ---------------------------------------------------------------------------
# DATOS: velas reales, con Twelve Data como fuente principal y Alpha Vantage
# como respaldo automatico si la principal falla
# ---------------------------------------------------------------------------

def _parsear_timestamp_utc(t):
    """Convierte el texto de fecha/hora que manda la API (en UTC) a un
    datetime consciente de zona horaria, para poder pasarlo a hora de Madrid."""
    formatos = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d")
    for fmt in formatos:
        try:
            return datetime.strptime(t, fmt).replace(tzinfo=ZoneInfo("UTC"))
        except ValueError:
            continue
    raise ValueError(f"No se pudo interpretar la fecha: {t}")


MINUTOS_POR_VELA = 15  # debe coincidir con GRANULARIDAD


def _solo_velas_cerradas(velas, minutos_por_vela=MINUTOS_POR_VELA):
    """Twelve Data (y Alpha Vantage) devuelven como ultima vela la que TODAVIA
    se esta formando. Si se analiza esa vela como si estuviera cerrada, las
    senales se disparan con precios a medio formar (repintan) y, como la
    vela queda marcada como procesada, su cierre real nunca se evalua. Aqui
    se descarta la ultima vela si su hora de apertura + duracion aun no paso."""
    if not velas:
        return velas
    try:
        apertura = _parsear_timestamp_utc(velas[-1]["t"])
    except ValueError:
        return velas
    if apertura + timedelta(minutes=minutos_por_vela) > datetime.now(timezone.utc):
        return velas[:-1]
    return velas


def _obtener_velas_twelvedata():
    """Pide velas reales (OHLC) de XAU/USD a Twelve Data, en UTC (para poder
    convertir nosotros mismos a hora de Madrid despues). Devuelve la lista
    en orden CRONOLOGICO (la mas vieja primero, la mas reciente al final)."""
    params = {
        "symbol": SIMBOLO,
        "interval": GRANULARIDAD,
        "outputsize": NUM_VELAS,
        "timezone": "UTC",
        "apikey": TWELVE_DATA_API_KEY,
    }
    r = requests.get(TWELVE_DATA_URL, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()

    if data.get("status") == "error":
        raise RuntimeError(f"Twelve Data error: {data.get('message')}")

    velas = []
    for v in data.get("values", []):
        volumen_bruto = v.get("volume")
        velas.append({
            "t": v["datetime"],
            "o": float(v["open"]),
            "h": float(v["high"]),
            "l": float(v["low"]),
            "c": float(v["close"]),
            "v": float(volumen_bruto) if volumen_bruto not in (None, "", "0") else None,
        })
    velas.reverse()  # Twelve Data manda lo mas reciente primero, lo invertimos
    return velas


def _obtener_velas_alphavantage():
    """Respaldo si Twelve Data falla (ej. se agotaron las 800 consultas del
    dia). Usa Alpha Vantage, otra fuente gratis con su propia cuota aparte."""
    if not ALPHA_VANTAGE_API_KEY:
        return []

    params = {
        "function": "FX_INTRADAY",
        "from_symbol": "XAU",
        "to_symbol": "USD",
        "interval": GRANULARIDAD,
        "outputsize": "compact",
        "apikey": ALPHA_VANTAGE_API_KEY,
    }
    r = requests.get(ALPHA_VANTAGE_URL, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()

    clave_serie = f"Time Series FX ({GRANULARIDAD})"
    serie = data.get(clave_serie, {})
    if not serie:
        raise RuntimeError(f"Alpha Vantage sin datos: {data.get('Note') or data.get('Error Message') or data}")

    velas = []
    for t, v in serie.items():
        # Alpha Vantage manda la hora en UTC tal cual, sin sufijo
        velas.append({
            "t": t,
            "o": float(v["1. open"]),
            "h": float(v["2. high"]),
            "l": float(v["3. low"]),
            "c": float(v["4. close"]),
            "v": None,
        })
    velas.sort(key=lambda x: x["t"])  # orden cronologico
    return velas


def _obtener_velas():
    """Intenta Twelve Data primero; si falla, intenta Alpha Vantage. Avisa a
    Discord (una sola vez, no cada 5 minutos) cuando cambia de fuente.
    Protegido con un lock: varias tareas (senales, estado del oro, boton)
    corren en hilos distintos y comparten _usando_respaldo."""
    with _lock_velas:
        return _obtener_velas_sin_lock()


def _obtener_velas_sin_lock():
    global _usando_respaldo

    try:
        velas = _obtener_velas_twelvedata()
        if _usando_respaldo:
            _usando_respaldo = False
            enviar_discord(
                "Volvimos a la fuente principal (Twelve Data)",
                "Twelve Data respondio de nuevo con normalidad. El bot deja "
                "de usar la fuente de respaldo.",
                color=0x639922
            )
        return velas

    except Exception as e:
        error = _sin_secretos(e)
        print(f"Twelve Data fallo ({error}), probando la fuente de respaldo...")
        try:
            velas = _obtener_velas_alphavantage()
            if velas and not _usando_respaldo:
                _usando_respaldo = True
                enviar_discord(
                    "Usando fuente de respaldo (Alpha Vantage)",
                    f"Twelve Data no respondio ({error}). El bot sigue funcionando "
                    f"con Alpha Vantage mientras tanto.",
                    color=0xEF9F27
                )
            return velas
        except Exception as e2:
            print(f"La fuente de respaldo tambien fallo: {_sin_secretos(e2)}")
            return []


def _obtener_velas_diarias():
    """Pide velas DIARIAS reales de XAU/USD a Twelve Data (una consulta
    aparte, pero solo se hace una vez por dia gracias al cache de abajo --
    el plan gratis de 800 consultas/dia sobra de sobra). Se usan para medir
    la tendencia de fondo con una referencia de verdad, en vez de aproximarla
    con las velas de 15 minutos."""
    params = {
        "symbol": SIMBOLO,
        "interval": "1day",
        "outputsize": 30,
        "timezone": "UTC",
        "apikey": TWELVE_DATA_API_KEY,
    }
    r = requests.get(TWELVE_DATA_URL, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    if data.get("status") == "error":
        raise RuntimeError(f"Twelve Data error (velas diarias): {data.get('message')}")

    velas = []
    for v in data.get("values", []):
        velas.append({"t": v["datetime"], "c": float(v["close"])})
    velas.reverse()  # cronologico: la mas vieja primero
    return velas


def _ema(valores, periodo):
    """EMA (media movil exponencial) simple, sin dependencias externas."""
    if len(valores) < periodo:
        return None
    k = 2 / (periodo + 1)
    ema_actual = sum(valores[:periodo]) / periodo
    for v in valores[periodo:]:
        ema_actual = v * k + ema_actual * (1 - k)
    return ema_actual


# Cache: solo se pide la tendencia diaria (via velas diarias) una vez por
# dia de Madrid, no en cada revision de 5 minutos -- evita gastar consultas
# de la API sin necesidad, ya que la tendencia de fondo no cambia cada rato.
_cache_tendencia_diaria = {"fecha": None, "tendencia": None}


def _obtener_tendencia_diaria(velas_intradia=None):
    """Calcula el sesgo de fondo comparando el precio actual contra la
    EMA de 20 periodos de las velas DIARIAS -- una referencia de tendencia
    real (la que usaria cualquier trader al mirar el grafico diario), en
    vez de aproximarla con la apertura/cierre de un solo dia en velas de
    15 minutos. Devuelve 'alcista', 'bajista' o None si no hay datos
    suficientes. Se recalcula como mucho una vez por dia (cache)."""
    global _cache_tendencia_diaria
    hoy = datetime.now(MADRID_TZ).date()

    if _cache_tendencia_diaria["fecha"] == hoy:
        return _cache_tendencia_diaria["tendencia"]

    try:
        velas_diarias = _obtener_velas_diarias()
        cierres = [v["c"] for v in velas_diarias]
        ema20 = _ema(cierres, 20)
        if ema20 is None or not cierres:
            tendencia = None
        else:
            precio_referencia = cierres[-1]
            if precio_referencia > ema20:
                tendencia = "alcista"
            elif precio_referencia < ema20:
                tendencia = "bajista"
            else:
                tendencia = None
    except Exception as e:
        print(f"No se pudo calcular la tendencia diaria con velas diarias ({_sin_secretos(e)}).")
        # Se devuelve la ultima conocida, pero SIN marcar la fecha de hoy: si
        # no, un solo fallo puntual (ej. un 429) dejaba el filtro sin
        # actualizar el resto del dia. Se reintenta en la siguiente revision.
        return _cache_tendencia_diaria["tendencia"]

    _cache_tendencia_diaria = {"fecha": hoy, "tendencia": tendencia}
    return tendencia


# ---------------------------------------------------------------------------
# RSI (Relative Strength Index) -- usado como confirmacion extra antes de
# mandar una senal, para filtrar entradas debiles
# ---------------------------------------------------------------------------

PERIODO_RSI = 14
RSI_ZONA_SOBRECOMPRA = 70
RSI_ZONA_SOBREVENTA = 30


def _calcular_serie_rsi(precios, periodo=PERIODO_RSI):
    """Calcula el RSI para cada vela usando el suavizado de Wilder (el
    metodo original y el que usan TradingView, MT4/5 y la mayoria de
    plataformas) -- asi el RSI que ve el bot coincide con el que ve la
    persona en su plataforma de graficos, en vez de dar numeros distintos
    por usar un promedio simple. Devuelve una lista del mismo largo que
    'precios', con None en las posiciones donde todavia no hay suficiente
    historial para calcularlo."""
    rsis = [None] * len(precios)
    if len(precios) < periodo + 1:
        return rsis

    cambios = [precios[i] - precios[i - 1] for i in range(1, len(precios))]
    ganancias = [max(c, 0) for c in cambios]
    perdidas = [max(-c, 0) for c in cambios]

    # Primer promedio: simple, sobre los primeros 'periodo' cambios (punto
    # de partida estandar del metodo de Wilder)
    promedio_ganancia = sum(ganancias[:periodo]) / periodo
    promedio_perdida = sum(perdidas[:periodo]) / periodo

    def _rsi_desde_promedios(pg, pp):
        if pp == 0:
            return 100.0
        rs = pg / pp
        return round(100 - (100 / (1 + rs)), 2)

    # El indice 'periodo' en 'cambios' corresponde al indice 'periodo + 1'
    # en 'precios' (cambios[0] es precios[1]-precios[0])
    rsis[periodo] = _rsi_desde_promedios(promedio_ganancia, promedio_perdida)

    # Resto de la serie: suavizado de Wilder (cada nuevo valor pesa 1/periodo
    # y arrastra el promedio anterior, en vez de recalcular sobre una
    # ventana fija) -- esto es lo que hace que sea "Wilder" y no una media movil comun
    for i in range(periodo + 1, len(cambios) + 1):
        g = ganancias[i - 1]
        p = perdidas[i - 1]
        promedio_ganancia = (promedio_ganancia * (periodo - 1) + g) / periodo
        promedio_perdida = (promedio_perdida * (periodo - 1) + p) / periodo
        rsis[i] = _rsi_desde_promedios(promedio_ganancia, promedio_perdida)

    return rsis


# ---------------------------------------------------------------------------
# ATR (Average True Range) -- volatilidad real, usada para el Stop Loss
# ---------------------------------------------------------------------------

def _calcular_serie_atr(velas, periodo=PERIODO_ATR):
    """Calcula el ATR (suavizado de Wilder, igual que el RSI de arriba) a
    partir del 'True Range' de cada vela: la mayor distancia entre el
    rango de la vela actual (high-low) y los gaps contra el cierre
    anterior. Devuelve una lista del mismo largo que 'velas', con None
    donde todavia no hay suficiente historial."""
    n = len(velas)
    atrs = [None] * n
    if n < periodo + 1:
        return atrs

    true_ranges = []
    for i in range(1, n):
        alto, bajo, cierre_prev = velas[i]["h"], velas[i]["l"], velas[i - 1]["c"]
        tr = max(alto - bajo, abs(alto - cierre_prev), abs(bajo - cierre_prev))
        true_ranges.append(tr)

    atr_actual = sum(true_ranges[:periodo]) / periodo
    atrs[periodo] = round(atr_actual, 4)

    for i in range(periodo + 1, len(true_ranges) + 1):
        atr_actual = (atr_actual * (periodo - 1) + true_ranges[i - 1]) / periodo
        atrs[i] = round(atr_actual, 4)

    return atrs


# ---------------------------------------------------------------------------
# DETECCION DE ESTRUCTURA: swings, BOS, CHoCH
# ---------------------------------------------------------------------------

def _detectar_swings(velas, fuerza=FUERZA_SWING):
    """Un swing high es una vela cuyo maximo es mas alto que las 'fuerza'
    velas anteriores Y las 'fuerza' velas siguientes (lo mismo para swing
    low, con minimos). Devuelve lista de (indice, 'high'/'low', precio)."""
    swings = []
    n = len(velas)
    for i in range(fuerza, n - fuerza):
        es_swing_high = all(velas[i]["h"] > velas[i - k]["h"] for k in range(1, fuerza + 1)) and \
                        all(velas[i]["h"] > velas[i + k]["h"] for k in range(1, fuerza + 1))
        es_swing_low = all(velas[i]["l"] < velas[i - k]["l"] for k in range(1, fuerza + 1)) and \
                       all(velas[i]["l"] < velas[i + k]["l"] for k in range(1, fuerza + 1))
        if es_swing_high:
            swings.append((i, "high", velas[i]["h"]))
        if es_swing_low:
            swings.append((i, "low", velas[i]["l"]))
    return swings


def _detectar_evento_estructura(velas, swings):
    """Compara el cierre de la ULTIMA vela contra el swing high y el swing
    low confirmados mas recientes, para detectar BOS o CHoCH.

    Devuelve None (sin evento) o un dict con el tipo de evento, la
    direccion, y el nivel de estructura que se rompio (util para el Stop Loss).
    """
    global _tendencia_estructura

    if not swings:
        return None

    ultimo_swing_high = next((s for s in reversed(swings) if s[1] == "high"), None)
    ultimo_swing_low = next((s for s in reversed(swings) if s[1] == "low"), None)

    ultima_vela = velas[-1]
    cierre = ultima_vela["c"]
    cierre_previo = velas[-2]["c"] if len(velas) >= 2 else None

    def _es_ruptura_nueva(swing, al_alza):
        """La ruptura cuenta solo en la vela que CRUZA el nivel (la anterior
        cerro del otro lado) y solo una vez por swing."""
        if swing is None or cierre_previo is None:
            return False
        clave = (swing[1], velas[swing[0]]["t"])
        if clave in _swings_rotos:
            return False
        if al_alza:
            cruza = cierre > swing[2] and cierre_previo <= swing[2]
        else:
            cruza = cierre < swing[2] and cierre_previo >= swing[2]
        if cruza:
            _swings_rotos.append(clave)
        return cruza

    evento = None

    if _es_ruptura_nueva(ultimo_swing_high, al_alza=True):
        tipo = "CHoCH" if _tendencia_estructura != "alcista" else "BOS"
        evento = {
            "tipo": tipo,
            "direccion": "alcista",
            "nivel_roto": ultimo_swing_high[2],
            "swing_opuesto": ultimo_swing_low[2] if ultimo_swing_low else None,
        }
        _tendencia_estructura = "alcista"

    elif _es_ruptura_nueva(ultimo_swing_low, al_alza=False):
        tipo = "CHoCH" if _tendencia_estructura != "bajista" else "BOS"
        evento = {
            "tipo": tipo,
            "direccion": "bajista",
            "nivel_roto": ultimo_swing_low[2],
            "swing_opuesto": ultimo_swing_high[2] if ultimo_swing_high else None,
        }
        _tendencia_estructura = "bajista"

    return evento


# ---------------------------------------------------------------------------
# PATRONES CHARTISTAS: Doble Techo/Suelo, Hombro-Cabeza-Hombro,
# Triangulos y Cunas -- usando los mismos swings de arriba
# ---------------------------------------------------------------------------

TOLERANCIA_PATRON_PCT = 0.15  # cuanto pueden diferir dos picos para considerarse "al mismo nivel"
UMBRAL_PENDIENTE_PLANA_PCT = 0.05  # por debajo de esto, una linea se considera "plana"


def _detectar_doble_techo_suelo(swings, velas):
    """Doble Techo: dos maximos casi iguales con un valle (neckline) entre
    ellos; se confirma cuando el precio cierra por debajo del valle.
    Doble Suelo es la imagen espejo (dos minimos, ruptura hacia arriba)."""
    highs = [s for s in swings if s[1] == "high"]
    lows = [s for s in swings if s[1] == "low"]
    cierre_actual = velas[-1]["c"]
    patrones = []

    # --- Doble Techo (bajista) ---
    if len(highs) >= 2:
        h1, h2 = highs[-2], highs[-1]
        diferencia_pct = abs(h2[2] - h1[2]) / h1[2] * 100
        valle_entre = [l for l in lows if h1[0] < l[0] < h2[0]]
        if diferencia_pct <= TOLERANCIA_PATRON_PCT and valle_entre:
            neckline = min(v[2] for v in valle_entre)
            clave = f"doble_techo_{velas[h2[0]]['t']}"
            if cierre_actual < neckline and clave not in _patrones_ya_avisados:
                _patrones_ya_avisados.add(clave)
                altura = h2[2] - neckline
                patrones.append({
                    "nombre": "Doble Techo",
                    "direccion": "bajista",
                    "entry": cierre_actual,
                    "stop_loss": round(h2[2] * 1.001, 2),
                    "take_profit": round(neckline - altura, 2),
                    "detalle": f"Dos maximos cerca de {round(h1[2],2)} y {round(h2[2],2)}, "
                               f"neckline en {round(neckline,2)}",
                    "indice": h2[0]
                })

    # --- Doble Suelo (alcista) ---
    if len(lows) >= 2:
        l1, l2 = lows[-2], lows[-1]
        diferencia_pct = abs(l2[2] - l1[2]) / l1[2] * 100
        pico_entre = [h for h in highs if l1[0] < h[0] < l2[0]]
        if diferencia_pct <= TOLERANCIA_PATRON_PCT and pico_entre:
            neckline = max(p[2] for p in pico_entre)
            clave = f"doble_suelo_{velas[l2[0]]['t']}"
            if cierre_actual > neckline and clave not in _patrones_ya_avisados:
                _patrones_ya_avisados.add(clave)
                altura = neckline - l2[2]
                patrones.append({
                    "nombre": "Doble Suelo",
                    "direccion": "alcista",
                    "entry": cierre_actual,
                    "stop_loss": round(l2[2] * 0.999, 2),
                    "take_profit": round(neckline + altura, 2),
                    "detalle": f"Dos minimos cerca de {round(l1[2],2)} y {round(l2[2],2)}, "
                               f"neckline en {round(neckline,2)}",
                    "indice": l2[0]
                })

    return patrones


def _detectar_hch(swings, velas):
    """Hombro-Cabeza-Hombro: tres maximos donde el del medio (cabeza) es el
    mas alto y los dos de los lados (hombros) son similares entre si, con
    dos valles formando el neckline. HCH invertido es la imagen espejo."""
    highs = [s for s in swings if s[1] == "high"]
    lows = [s for s in swings if s[1] == "low"]
    cierre_actual = velas[-1]["c"]
    patrones = []

    # --- HCH normal (bajista) ---
    if len(highs) >= 3:
        h_izq, cabeza, h_der = highs[-3], highs[-2], highs[-1]
        hombros_similares = abs(h_der[2] - h_izq[2]) / h_izq[2] * 100 <= TOLERANCIA_PATRON_PCT * 3
        cabeza_mas_alta = cabeza[2] > h_izq[2] and cabeza[2] > h_der[2]
        valles = [l for l in lows if h_izq[0] < l[0] < h_der[0]]

        if hombros_similares and cabeza_mas_alta and len(valles) >= 2:
            neckline = sum(v[2] for v in valles) / len(valles)
            clave = f"hch_{velas[h_der[0]]['t']}"
            if cierre_actual < neckline and clave not in _patrones_ya_avisados:
                _patrones_ya_avisados.add(clave)
                altura = cabeza[2] - neckline
                patrones.append({
                    "nombre": "Hombro-Cabeza-Hombro",
                    "direccion": "bajista",
                    "entry": cierre_actual,
                    "stop_loss": round(h_der[2] * 1.001, 2),
                    "take_profit": round(neckline - altura, 2),
                    "detalle": f"Cabeza en {round(cabeza[2],2)}, neckline aprox {round(neckline,2)}",
                    "indice": h_der[0]
                })

    # --- HCH invertido (alcista) ---
    if len(lows) >= 3:
        l_izq, cabeza, l_der = lows[-3], lows[-2], lows[-1]
        hombros_similares = abs(l_der[2] - l_izq[2]) / l_izq[2] * 100 <= TOLERANCIA_PATRON_PCT * 3
        cabeza_mas_baja = cabeza[2] < l_izq[2] and cabeza[2] < l_der[2]
        picos = [h for h in highs if l_izq[0] < h[0] < l_der[0]]

        if hombros_similares and cabeza_mas_baja and len(picos) >= 2:
            neckline = sum(p[2] for p in picos) / len(picos)
            clave = f"hch_inv_{velas[l_der[0]]['t']}"
            if cierre_actual > neckline and clave not in _patrones_ya_avisados:
                _patrones_ya_avisados.add(clave)
                altura = neckline - cabeza[2]
                patrones.append({
                    "nombre": "Hombro-Cabeza-Hombro Invertido",
                    "direccion": "alcista",
                    "entry": cierre_actual,
                    "stop_loss": round(l_der[2] * 0.999, 2),
                    "take_profit": round(neckline + altura, 2),
                    "detalle": f"Cabeza en {round(cabeza[2],2)}, neckline aprox {round(neckline,2)}",
                    "indice": l_der[0]
                })

    return patrones


def _detectar_triangulos_cunas(swings, velas):
    """Analiza la pendiente de los ultimos 3 maximos y los ultimos 3 minimos
    para clasificar el patron. Esto es una aproximacion por pendientes, no
    un ajuste geometrico exacto -- se reporta como CONTEXTO/SESGO, sin
    Entry/SL/TP inventados, porque estos patrones necesitan que la persona
    confirme la ruptura por su cuenta."""
    highs = [s for s in swings if s[1] == "high"][-3:]
    lows = [s for s in swings if s[1] == "low"][-3:]

    if len(highs) < 3 or len(lows) < 3:
        return None

    pendiente_highs_pct = (highs[-1][2] - highs[0][2]) / highs[0][2] * 100
    pendiente_lows_pct = (lows[-1][2] - lows[0][2]) / lows[0][2] * 100

    highs_planos = abs(pendiente_highs_pct) <= UMBRAL_PENDIENTE_PLANA_PCT
    lows_planos = abs(pendiente_lows_pct) <= UMBRAL_PENDIENTE_PLANA_PCT

    if highs_planos and pendiente_lows_pct > UMBRAL_PENDIENTE_PLANA_PCT:
        nombre, sesgo = "Triangulo Ascendente", "alcista (tipicamente)"
    elif lows_planos and pendiente_highs_pct < -UMBRAL_PENDIENTE_PLANA_PCT:
        nombre, sesgo = "Triangulo Descendente", "bajista (tipicamente)"
    elif pendiente_highs_pct < -UMBRAL_PENDIENTE_PLANA_PCT and pendiente_lows_pct > UMBRAL_PENDIENTE_PLANA_PCT:
        nombre, sesgo = "Triangulo Simetrico", "neutral, esperar ruptura"
    elif pendiente_highs_pct > UMBRAL_PENDIENTE_PLANA_PCT and pendiente_lows_pct > UMBRAL_PENDIENTE_PLANA_PCT:
        nombre, sesgo = "Cuna Alcista (rising wedge)", "bajista (tipicamente, patron de reversion)"
    elif pendiente_highs_pct < -UMBRAL_PENDIENTE_PLANA_PCT and pendiente_lows_pct < -UMBRAL_PENDIENTE_PLANA_PCT:
        nombre, sesgo = "Cuna Bajista (falling wedge)", "alcista (tipicamente, patron de reversion)"
    else:
        return None

    clave = f"{nombre}_{velas[highs[-1][0]]['t']}_{velas[lows[-1][0]]['t']}"
    if clave in _patrones_ya_avisados:
        return None
    _patrones_ya_avisados.add(clave)

    return {
        "nombre": nombre,
        "sesgo": sesgo,
        "detalle": f"Pendiente maximos: {round(pendiente_highs_pct,2)}% | "
                   f"Pendiente minimos: {round(pendiente_lows_pct,2)}%"
    }


# ---------------------------------------------------------------------------
# EQH / EQL: zonas de liquidez (maximos/minimos casi iguales)
# ---------------------------------------------------------------------------

def _detectar_liquidez(swings):
    """Busca pares de swing highs (o lows) muy cercanos entre si -- eso se
    interpreta como una 'zona de liquidez' (EQH o EQL). Devuelve dos listas
    de niveles de precio: [eqh...], [eql...]."""
    highs = sorted([s[2] for s in swings if s[1] == "high"])
    lows = sorted([s[2] for s in swings if s[1] == "low"])

    eqh = []
    for i in range(len(highs) - 1):
        diferencia_pct = abs(highs[i + 1] - highs[i]) / highs[i] * 100
        if diferencia_pct <= TOLERANCIA_EQH_PCT:
            eqh.append(round((highs[i] + highs[i + 1]) / 2, 2))

    eql = []
    for i in range(len(lows) - 1):
        diferencia_pct = abs(lows[i + 1] - lows[i]) / lows[i] * 100
        if diferencia_pct <= TOLERANCIA_EQH_PCT:
            eql.append(round((lows[i] + lows[i + 1]) / 2, 2))

    return eqh, eql


# ---------------------------------------------------------------------------
# FVG: Fair Value Gap (huecos de 3 velas)
# ---------------------------------------------------------------------------

def _detectar_fvg_recientes(velas, max_resultados=2):
    """Revisa las velas en tripletes consecutivos para encontrar FVGs, y
    devuelve solo los que todavia estan 'sin rellenar' (el precio no ha
    vuelto a tocar esa zona desde que se formo)."""
    zonas = []
    n = len(velas)

    for i in range(2, n):
        vela_1 = velas[i - 2]
        vela_3 = velas[i]

        if vela_1["h"] < vela_3["l"]:
            zonas.append({"tipo": "alcista", "desde": vela_1["h"], "hasta": vela_3["l"], "indice": i})
        elif vela_1["l"] > vela_3["h"]:
            zonas.append({"tipo": "bajista", "desde": vela_3["h"], "hasta": vela_1["l"], "indice": i})

    # Marcar como "rellenado" cualquier FVG que una vela posterior ya haya vuelto a tocar
    sin_rellenar = []
    for z in zonas:
        rellenado = False
        for vela_post in velas[z["indice"] + 1:]:
            if vela_post["l"] <= z["hasta"] and vela_post["h"] >= z["desde"]:
                rellenado = True
                break
        if not rellenado:
            sin_rellenar.append(z)

    return sin_rellenar[-max_resultados:]


# ---------------------------------------------------------------------------
# LOGICA PRINCIPAL DE LA SENAL
# ---------------------------------------------------------------------------

def revisar_senal():
    global _ultima_vela_procesada, _contador_senales_hoy

    if en_pausa_fin_de_semana():
        print("En pausa de fin de semana -- se salta revisar_senal()")
        return

    if not _dentro_de_horario_operativo():  # [V3 -- agregado]
        print(f"Fuera del horario operativo ({HORA_INICIO_OPERATIVA}-{HORA_FIN_OPERATIVA} Madrid) -- se salta revisar_senal().")
        return

    _resetear_contador_si_cambio_el_dia()

    if _en_ventana_blackout_noticias():
        print("Dentro de una ventana de blackout por noticias -- no se mandan senales nuevas de estructura.")
        # Nota: se sigue dejando pasar el chequeo para no perder el registro de
        # patrones/estructura internamente, pero el envio de la senal principal
        # se corta mas abajo con el mismo chequeo antes de avisar por Discord.

    try:
        # Dato fresco (max_minutos=0) que ademas queda en el cache para el
        # estado del oro y el boton; y solo velas CERRADAS para el analisis.
        velas = _solo_velas_cerradas(_obtener_velas_cacheadas(max_minutos=0))
        if len(velas) < (FUERZA_SWING * 2 + 5):
            print("Senal XAU/USD: no hay suficientes velas todavia.")
            return

        # Seguimiento de resultados: se revisa en cada ciclo (haya o no vela
        # nueva para una senal de estructura), para no perder ninguna vela
        # nueva en la comparacion contra TP/SL de las senales abiertas.
        _seguir_senales_abiertas(velas)

        # Si la ultima vela cerrada es la misma que ya procesamos, no hacer nada
        # (evita repetir la misma senal mientras se espera a que cierre la siguiente)
        timestamp_ultima_vela = velas[-1]["t"]
        if timestamp_ultima_vela == _ultima_vela_procesada:
            return
        _ultima_vela_procesada = timestamp_ultima_vela

        if ESTRATEGIA_SENALES == "fvg":
            _revisar_fvg(velas)
            return

        swings = _detectar_swings(velas)
        serie_rsi = _calcular_serie_rsi([v["c"] for v in velas])
        rsi_actual = serie_rsi[-1]
        serie_atr = _calcular_serie_atr(velas)
        atr_actual = serie_atr[-1]

        # Si estamos en ventana de blackout por noticias, no mandamos ninguna
        # senal nueva con Entry/SL/TP (ni patrones ni estructura) -- solo se
        # deja pasar el aviso de contexto de triangulos/cunas, que no invita
        # a entrar de inmediato.
        en_blackout = _en_ventana_blackout_noticias()

        # Ventana de sesion: solo se mandan senales de entrada mientras haya
        # al menos una sesion abierta (Sidney/Tokio/Londres/Nueva York) --
        # entre las 4 cubren casi todo el dia, solo queda fuera la hora
        # muerta entre el cierre de NY y la apertura de Sidney.
        sesiones_activas = _sesiones_activas_ahora()
        fuera_de_ventana = REQUERIR_SESION_ACTIVA and not sesiones_activas

        # Veredicto del dia por apertura de sesiones (Tokio/Londres/NY/Sidney)
        detalle_sesiones, veredicto_sesiones = _sesgo_por_apertura_sesiones(velas)
        texto_veredicto = _texto_veredicto_sesiones(detalle_sesiones, veredicto_sesiones)
        print(texto_veredicto)

        # Filtro de tendencia, comun a los tres bots: la EMA20 de velas
        # DIARIAS y la direccion del dia tienen que coincidir. Ambas alcistas
        # -> solo BUY; ambas bajistas -> solo SELL; si no coinciden ('mixta')
        # no sale ninguna senal. Ningun tipo de senal se salta este filtro.
        # El veredicto por sesiones se sigue imprimiendo solo como informacion.
        tendencia_ema20 = _obtener_tendencia_diaria(velas)
        direccion_dia = _direccion_del_dia(velas)
        tendencia_diaria = _tendencia_combinada(tendencia_ema20, direccion_dia)
        texto_tendencia = f"EMA20 diaria {tendencia_ema20 or 'sin dato'} / dia {direccion_dia or 'sin dato'}"
        if tendencia_diaria == "mixta":
            print(f"Tendencia mixta ({texto_tendencia}) -- hoy no se mandan senales.")

        def _a_favor_del_dia(direccion):
            return tendencia_diaria is None or tendencia_diaria == direccion

        def _bloqueada_por_tendencia(nombre, direccion):
            if _a_favor_del_dia(direccion):
                return False
            print(f"{nombre} {direccion} descartado: tendencia {tendencia_diaria} ({texto_tendencia}).")
            return True

        # Confirmacion de liquidez/volumen sobre la vela que dispara la senal
        # (misma vela para patrones y estructura en este ciclo de revision)
        confirma_liquidez, texto_liquidez = _confirma_liquidez_y_volumen(velas, atr_actual)

        no_enviar_entradas = en_blackout or fuera_de_ventana or not confirma_liquidez
        if fuera_de_ventana:
            print("Ninguna sesion abierta ahora mismo (hora muerta NY-Sidney) -- no se mandan entradas.")
        if not confirma_liquidez:
            print(f"Liquidez/volumen insuficiente en la vela actual ({texto_liquidez}) -- no se mandan entradas.")

        # --- Patrones chartistas (independientes del BOS/CHoCH) ---
        for patron in ([] if no_enviar_entradas else (_detectar_doble_techo_suelo(swings, velas) + _detectar_hch(swings, velas))):
            if _bloqueada_por_tendencia(f"Patron {patron['nombre']}", patron["direccion"]):
                continue
            # Confirmacion por RSI: un techo (bajista) vale mas si el RSI
            # estuvo en sobrecompra antes de formarse; un suelo (alcista)
            # vale mas si el RSI estuvo en sobreventa.
            idx = patron["indice"]
            ventana_rsi = [r for r in serie_rsi[max(0, idx - 10):idx + 1] if r is not None]

            if patron["direccion"] == "bajista":
                rsi_confirma = bool(ventana_rsi) and max(ventana_rsi) >= RSI_ZONA_SOBRECOMPRA - 5
            else:
                rsi_confirma = bool(ventana_rsi) and min(ventana_rsi) <= RSI_ZONA_SOBREVENTA + 5

            if not rsi_confirma:
                print(f"Patron {patron['nombre']} detectado, pero el RSI no lo confirma -- no se manda.")
                continue

            tipo_senal_patron = "BUY" if patron["direccion"] == "alcista" else "SELL"
            color_patron = 0x5DCAA5 if patron["direccion"] == "alcista" else 0xE24B4A

            # [V3 -- agregado] Score de confianza + multi-timeframe. Por debajo
            # del minimo (SCORE_UMBRAL_NORMAL) la senal no se manda.
            etiqueta_calidad_patron, score_patron, detalle_mtf_patron = _etiqueta_calidad_y_score(
                patron["direccion"],
                [
                    ("Patron chartista confirmado", True, 30),
                    ("RSI de reversion confirmado", True, 20),
                    ("Tendencia diaria a favor (EMA20 + dia)", tendencia_diaria is not None, 15),
                    ("Liquidez/volumen confirmado", confirma_liquidez, 15),
                    ("Sesion activa", not fuera_de_ventana, 10),
                ]
            )
            if _descartada_por_score(f"Patron {patron['nombre']}", score_patron):
                continue
            print(f"Patron {patron['nombre']} confirmado ({tipo_senal_patron}, {etiqueta_calidad_patron} "
                  f"{score_patron}/100) -- mandando senal limpia a Discord.")
            enviar_discord(
                f"{tipo_senal_patron} {etiqueta_calidad_patron} ({score_patron}/100)",
                f"Entrada: {patron['entry']}\n"
                f"Stop loss: {patron['stop_loss']}\n"
                f"Take Profit: {patron['take_profit']}",
                color=color_patron
            )
            id_senal_patron = _abrir_seguimiento_senal(
                patron["direccion"], patron["entry"], patron["stop_loss"], patron["take_profit"], velas[-1]["t"],
                tipo_evento=patron["nombre"]
            )
            _registrar_senal_historial(
                id_senal_patron, patron["nombre"], patron["direccion"], patron["entry"],
                patron["stop_loss"], patron["take_profit"], rsi_actual, extra=f"patron chartista, score={score_patron}"
            )

        # [V3 -- agregado] Bandera/Banderin: patrones de CONTINUACION (no de
        # reversion), por eso usan la banda de RSI de impulso sano (la misma
        # banda ya calibrada para BOS/CHoCH: 45-80 alcista, 20-55 bajista)
        # en vez de la de sobrecompra/sobreventa que usa el loop de arriba.
        for patron_cont in ([] if no_enviar_entradas else _detectar_banderas_banderines(velas)):
            if _bloqueada_por_tendencia(f"[V3] {patron_cont['nombre']}", patron_cont["direccion"]):
                continue
            if rsi_actual is None:
                rsi_confirma_cont = True
            elif patron_cont["direccion"] == "alcista":
                rsi_confirma_cont = 45 <= rsi_actual < 80
            else:
                rsi_confirma_cont = 20 < rsi_actual <= 55

            if not rsi_confirma_cont:
                print(f"[V3] {patron_cont['nombre']} detectado, pero el RSI ({rsi_actual}) no confirma impulso sano -- no se manda.")
                continue

            tipo_senal_cont = "BUY" if patron_cont["direccion"] == "alcista" else "SELL"
            color_cont = 0x5DCAA5 if patron_cont["direccion"] == "alcista" else 0xE24B4A

            etiqueta_calidad_cont, score_cont, _detalle_mtf_cont = _etiqueta_calidad_y_score(
                patron_cont["direccion"],
                [
                    ("Patron de continuacion confirmado", True, 30),
                    ("RSI de impulso sano", rsi_confirma_cont, 20),
                    ("Tendencia diaria a favor (EMA20 + dia)", tendencia_diaria is not None, 15),
                    ("Liquidez/volumen confirmado", confirma_liquidez, 15),
                    ("Sesion activa", not fuera_de_ventana, 10),
                ]
            )
            if _descartada_por_score(f"[V3] {patron_cont['nombre']}", score_cont):
                continue
            print(f"[V3] {patron_cont['nombre']} confirmado ({tipo_senal_cont}, {etiqueta_calidad_cont} "
                  f"{score_cont}/100) -- mandando senal limpia a Discord.")
            enviar_discord(
                f"{tipo_senal_cont} {etiqueta_calidad_cont} ({score_cont}/100)",
                f"Entrada: {patron_cont['entry']}\n"
                f"Stop loss: {patron_cont['stop_loss']}\n"
                f"Take Profit: {patron_cont['take_profit']}",
                color=color_cont
            )
            id_senal_cont = _abrir_seguimiento_senal(
                patron_cont["direccion"], patron_cont["entry"], patron_cont["stop_loss"],
                patron_cont["take_profit"], velas[-1]["t"], tipo_evento=patron_cont["nombre"]
            )
            _registrar_senal_historial(
                id_senal_cont, patron_cont["nombre"], patron_cont["direccion"], patron_cont["entry"],
                patron_cont["stop_loss"], patron_cont["take_profit"], rsi_actual,
                extra=f"patron de continuacion, score={score_cont}"
            )

        # [V3 -- agregado] Barrido de liquidez (sweep): el precio supera una
        # zona EQH/EQL conocida y revierte -- patron clasico de caza de stops
        # antes de un giro. Independiente del BOS/CHoCH y de los patrones de
        # arriba.
        eqh_v3, eql_v3 = _detectar_liquidez(swings)
        barrido = None if no_enviar_entradas else _detectar_barrido_liquidez(velas, eqh_v3, eql_v3)
        if barrido and _bloqueada_por_tendencia("[V3] Barrido de liquidez", barrido["direccion"]):
            barrido = None
        if barrido:
            tipo_senal_barrido = "BUY" if barrido["direccion"] == "alcista" else "SELL"
            color_barrido = 0x5DCAA5 if barrido["direccion"] == "alcista" else 0xE24B4A
            riesgo_barrido = abs(barrido["entry"] - barrido["stop_loss"])
            take_profit_barrido = round(
                barrido["entry"] + riesgo_barrido * RATIO_RIESGO_BENEFICIO_RESPALDO
                if barrido["direccion"] == "alcista"
                else barrido["entry"] - riesgo_barrido * RATIO_RIESGO_BENEFICIO_RESPALDO, 2
            )
            etiqueta_calidad_barrido, score_barrido, _detalle_mtf_barrido = _etiqueta_calidad_y_score(
                barrido["direccion"],
                [
                    ("Barrido de liquidez confirmado", True, 30),
                    ("Tendencia diaria a favor (EMA20 + dia)", tendencia_diaria is not None, 15),
                    ("Liquidez/volumen confirmado", confirma_liquidez, 15),
                    ("Sesion activa", not fuera_de_ventana, 10),
                ]
            )
            if _descartada_por_score(f"[V3] Barrido de liquidez {barrido['direccion']}", score_barrido):
                barrido = None
        if barrido:
            print(f"[V3] Barrido de liquidez {barrido['direccion']} confirmado ({tipo_senal_barrido}, "
                  f"{etiqueta_calidad_barrido} {score_barrido}/100) -- mandando senal limpia a Discord.")
            enviar_discord(
                f"{tipo_senal_barrido} {etiqueta_calidad_barrido} ({score_barrido}/100) -- barrido de liquidez",
                f"Entrada: {barrido['entry']}\n"
                f"Stop loss: {barrido['stop_loss']}\n"
                f"Take Profit: {take_profit_barrido}",
                color=color_barrido
            )
            id_senal_barrido = _abrir_seguimiento_senal(
                barrido["direccion"], barrido["entry"], barrido["stop_loss"], take_profit_barrido, velas[-1]["t"],
                tipo_evento="Barrido de liquidez"
            )
            _registrar_senal_historial(
                id_senal_barrido, "Barrido de liquidez", barrido["direccion"], barrido["entry"],
                barrido["stop_loss"], take_profit_barrido, rsi_actual, extra=f"score={score_barrido}"
            )

        patron_geometrico = _detectar_triangulos_cunas(swings, velas)
        if patron_geometrico:
            # Aviso de CONTEXTO sin Entry/SL/TP -- se queda solo interno
            # (print), no se manda a Discord, porque no es una senal operable.
            print(f"Patron chartista de contexto formandose: {patron_geometrico['nombre']} "
                  f"(sesgo {patron_geometrico['sesgo']}) -- no se manda a Discord, no trae Entry/SL/TP.")

        evento = _detectar_evento_estructura(velas, swings)

        if evento is None:
            return  # sin cambio de estructura en esta vela, no hay nada mas que avisar

        if no_enviar_entradas:
            razon = ("blackout por noticias" if en_blackout else
                      "ninguna sesion abierta ahora mismo (hora muerta)" if fuera_de_ventana else
                      f"liquidez/volumen insuficiente ({texto_liquidez})")
            print(f"Senal XAU/USD: {evento['tipo']} {evento['direccion']} detectado, pero {razon} -- no se manda.")
            return

        if _contador_senales_hoy >= MAX_SENALES_ESTRUCTURA_POR_DIA:
            print(f"Senal XAU/USD: {evento['tipo']} {evento['direccion']} detectado, pero ya se "
                  f"alcanzo el limite de {MAX_SENALES_ESTRUCTURA_POR_DIA} senales de estructura hoy -- no se manda.")
            return

        # Ni BOS ni CHoCH se mandan contra la EMA20 diaria (antes el CHoCH
        # contra-tendencia se mandaba etiquetado como tal).
        if _bloqueada_por_tendencia(f"Senal XAU/USD: {evento['tipo']}", evento["direccion"]):
            return

        # Filtro de RSI: antes exigia una banda estrecha (50-70 para BUY,
        # 30-50 para SELL) que descartaba impulsos fuertes -- una vela muy
        # pronunciada en la ruptura empuja el RSI mas alla de 70 (o por
        # debajo de 30) justo quando esta pasando lo mas interesante, y esa
        # senal se perdia. Ahora se amplia el margen (45-80 para BUY,
        # 20-55 para SELL) para dejar pasar impulsos fuertes, pero se sigue
        # bloqueando lo verdaderamente plano (RSI muy cerca de 50 sin
        # impulso real) y lo verdaderamente agotado (RSI extremo >80 o <20,
        # donde ya es mas probable un retroceso que una continuacion).
        if rsi_actual is not None:
            if evento["direccion"] == "alcista":
                rsi_confirma = 45 <= rsi_actual < 80
            else:
                rsi_confirma = 20 < rsi_actual <= 55

            if not rsi_confirma:
                print(
                    f"Senal XAU/USD: {evento['tipo']} {evento['direccion']} detectado, "
                    f"pero el RSI ({rsi_actual}) no confirma -- no se manda."
                )
                return

        precio_actual = velas[-1]["c"]
        eqh, eql = _detectar_liquidez(swings)
        fvgs = _detectar_fvg_recientes(velas)

        # Colchon del Stop Loss: si hay ATR disponible, se usa un multiplo de
        # la volatilidad real (mas lejos en dias movidos, mas cerca en dias
        # tranquilos); si todavia no hay suficiente historial para el ATR,
        # se cae al margen fijo de antes como respaldo.
        colchon = (MULTIPLICADOR_ATR_SL * atr_actual) if atr_actual else None

        if evento["direccion"] == "alcista":
            tipo_senal = "BUY"
            # Stop Loss: debajo del swing que confirmo la estructura, menos un
            # colchon de ATR (o el margen fijo de respaldo si no hay ATR)
            if evento["swing_opuesto"]:
                stop_loss = round(evento["swing_opuesto"] - colchon, 2) if colchon else round(evento["swing_opuesto"] * 0.999, 2)
            else:
                stop_loss = round(precio_actual - colchon, 2) if colchon else round(precio_actual * 0.995, 2)
            # Take Profit: el EQH mas cercano por encima del precio actual, si existe
            objetivos = sorted([n for n in eqh if n > precio_actual])
            take_profit = objetivos[0] if objetivos else round(precio_actual + (precio_actual - stop_loss) * RATIO_RIESGO_BENEFICIO_RESPALDO, 2)
            color = 0x5DCAA5
        else:
            tipo_senal = "SELL"
            if evento["swing_opuesto"]:
                stop_loss = round(evento["swing_opuesto"] + colchon, 2) if colchon else round(evento["swing_opuesto"] * 1.001, 2)
            else:
                stop_loss = round(precio_actual + colchon, 2) if colchon else round(precio_actual * 1.005, 2)
            objetivos = sorted([n for n in eql if n < precio_actual], reverse=True)
            take_profit = objetivos[0] if objetivos else round(precio_actual - (stop_loss - precio_actual) * RATIO_RIESGO_BENEFICIO_RESPALDO, 2)
            color = 0xE24B4A

        # NOTA: FVG, ATR, sesiones, veredicto del dia y RSI se siguen
        # calculando y filtrando por dentro (ver arriba), solo que ya no se
        # incluyen en el texto que se manda a Discord -- se deja el mensaje
        # limpio con solo lo operable.
        etiqueta_calidad_estructura, score_estructura, detalle_mtf_estructura = _etiqueta_calidad_y_score(
            evento["direccion"],
            [
                (f"{evento['tipo']} confirmado", True, 25),
                ("RSI favorable", True, 20),
                ("Tendencia diaria a favor (EMA20 + dia)", tendencia_diaria is not None, 15),
                ("FVG alineado", bool(fvgs), 10),
                ("Liquidez/volumen confirmado", confirma_liquidez, 10),
                ("Sesion activa", not fuera_de_ventana, 10),
            ]
        )
        titulo_aviso = f"{tipo_senal} {etiqueta_calidad_estructura} ({score_estructura}/100)"
        print(f"Senal {evento['tipo']} {evento['direccion']} confirmada -- mandando senal limpia a Discord "
              f"(senal {_contador_senales_hoy + 1} de {MAX_SENALES_ESTRUCTURA_POR_DIA} hoy).")

        if _descartada_por_score(f"Senal {evento['tipo']} {evento['direccion']}", score_estructura):
            return

        enviar_discord(
            titulo_aviso,
            f"Entrada: {precio_actual}\n"
            f"Stop loss: {stop_loss}\n"
            f"Take Profit: {take_profit}",
            color=color
        )

        _contador_senales_hoy += 1
        id_senal_estructura = _abrir_seguimiento_senal(
            evento["direccion"], precio_actual, stop_loss, take_profit, velas[-1]["t"],
            tipo_evento=evento["tipo"]
        )
        _registrar_senal_historial(
            id_senal_estructura, evento["tipo"], evento["direccion"], precio_actual, stop_loss, take_profit,
            rsi_actual, extra=f"ATR={atr_actual}, score={score_estructura}"
        )

    except Exception as e:
        print(f"Error revisando senal XAU/USD: {_sin_secretos(e)}")


# ---------------------------------------------------------------------------
# REPORTE BAJO DEMANDA: lo que se manda cuando alguien presiona el boton
# ---------------------------------------------------------------------------

def generar_reporte_bajo_demanda():
    """Genera una 'foto' del estado actual del mercado, sin esperar a que
    cierre una vela ni a que se cumpla ningun filtro -- para cuando la
    persona quiere saber YA si hay algo interesante pasando. No modifica
    ningun estado interno (no interfiere con las alertas automaticas).

    El calculo de RSI, ATR, tendencia, sesiones, liquidez y FVG se sigue
    haciendo por dentro igual que siempre (para decidir si hay o no sesgo
    claro), pero el mensaje que se manda a Discord se deja reducido a solo
    BUY/SELL + Entrada/Stop loss/Take Profit, igual que las senales
    automaticas."""
    if en_pausa_fin_de_semana():
        return discord.Embed(
            title="El mercado esta cerrado (fin de semana)",
            description=(
                "XAU/USD no opera de viernes en la noche a domingo en la noche "
                "(hora Madrid). El bot vuelve a revisar solo apenas reabra el mercado."
            ),
            color=0xEF9F27
        )
    try:
        velas = _obtener_velas_cacheadas()
        if len(velas) < (FUERZA_SWING * 2 + 5):
            return discord.Embed(
                title="Todavia no hay suficientes datos",
                description="Intenta de nuevo en unos minutos.",
                color=0xEF9F27
            )

        swings = _detectar_swings(velas)
        serie_atr = _calcular_serie_atr(velas)
        atr_actual = serie_atr[-1]
        precio_actual = velas[-1]["c"]

        highs = [s for s in swings if s[1] == "high"]
        lows = [s for s in swings if s[1] == "low"]
        ultimo_high = highs[-1][2] if highs else None
        ultimo_low = lows[-1][2] if lows else None

        eqh, eql = _detectar_liquidez(swings)
        colchon = (MULTIPLICADOR_ATR_SL * atr_actual) if atr_actual else None

        if ultimo_high and precio_actual > ultimo_high:
            tipo_senal = "BUY"
            color = 0x5DCAA5
            entrada = precio_actual
            if ultimo_low:
                stop_loss = round(ultimo_low - colchon, 2) if colchon else round(ultimo_low * 0.999, 2)
            else:
                stop_loss = round(precio_actual - colchon, 2) if colchon else round(precio_actual * 0.995, 2)
            objetivos = sorted([n for n in eqh if n > precio_actual])
            take_profit = objetivos[0] if objetivos else round(entrada + (entrada - stop_loss) * RATIO_RIESGO_BENEFICIO_RESPALDO, 2)

        elif ultimo_low and precio_actual < ultimo_low:
            tipo_senal = "SELL"
            color = 0xE24B4A
            entrada = precio_actual
            if ultimo_high:
                stop_loss = round(ultimo_high + colchon, 2) if colchon else round(ultimo_high * 1.001, 2)
            else:
                stop_loss = round(precio_actual + colchon, 2) if colchon else round(precio_actual * 1.005, 2)
            objetivos = sorted([n for n in eql if n < precio_actual], reverse=True)
            take_profit = objetivos[0] if objetivos else round(entrada - (stop_loss - entrada) * RATIO_RIESGO_BENEFICIO_RESPALDO, 2)

        else:
            return discord.Embed(
                title="Sin senal clara ahora mismo",
                description="El precio esta dentro del rango, sin ruptura confirmada.",
                color=0xEF9F27
            )

        embed = discord.Embed(
            title=tipo_senal,
            description=(
                f"Entrada: {entrada}\n"
                f"Stop loss: {stop_loss}\n"
                f"Take Profit: {take_profit}"
            ),
            color=color
        )
        return embed

    except Exception as e:
        return discord.Embed(title="Error generando el reporte", description=_sin_secretos(e), color=0xE24B4A)


class VistaMonitor(discord.ui.View):
    """El boton fijo que se queda en el canal. timeout=None para que no
    caduque nunca, y custom_id fijo para que siga funcionando aunque el
    bot se reinicie (Render lo reinicia de vez en cuando)."""
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Monitorear compra/venta ahora", style=discord.ButtonStyle.primary,
                        emoji="🔍", custom_id="monitorear_ahora_xauusd")
    async def boton_monitorear(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(thinking=True)
        embed = await asyncio.to_thread(generar_reporte_bajo_demanda)
        await interaction.followup.send(embed=embed)

    # Lo mismo que !stats, pero con boton: funciona aunque el bot no tenga el
    # intent "Message Content" activado en el portal de Discord.
    @discord.ui.button(label="Estadisticas", style=discord.ButtonStyle.secondary,
                        emoji="📊", custom_id="estadisticas_senales")
    async def boton_estadisticas(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(thinking=True)
        embed = await asyncio.to_thread(generar_reporte_estadisticas)
        await interaction.followup.send(embed=embed)

    # Lo mismo que !USTEC (tus operaciones manuales del Nasdaq).
    @discord.ui.button(label="USTEC", style=discord.ButtonStyle.secondary,
                        emoji="📈", custom_id="operaciones_ustec")
    async def boton_ustec(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(thinking=True)
        embed = await asyncio.to_thread(generar_reporte_ustec)
        await interaction.followup.send(embed=embed)

    # Estadistica de la caja (2026-12-28): operaciones, ganadoras, en perdida, acierto y €.
    @discord.ui.button(label="Caja", style=discord.ButtonStyle.secondary,
                        emoji="📦", custom_id="estadisticas_caja")
    async def boton_caja(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(thinking=True)
        embed = await asyncio.to_thread(generar_estadistica_caja)
        await interaction.followup.send(embed=embed)


# ---------------------------------------------------------------------------
# RESPALDO DEL HISTORIAL EN DISCORD (2026-10-16): el disco de Northflank no se
# conserva entre despliegues, asi que los historiales (los que lee !stats), las
# senales abiertas y el estado del Nasdaq se guardan como adjuntos de UN mensaje
# fijado del propio bot, que se edita cuando algo cambia. Al arrancar, si el
# disco viene vacio, se recuperan de ahi. Igual que en fusion.
# ---------------------------------------------------------------------------

RESPALDO_DISCORD_ACTIVO = True
DISCORD_CHANNEL_ID_RESPALDO = int(os.environ.get("DISCORD_CHANNEL_ID_RESPALDO", "0") or "0")
MARCA_RESPALDO = "📦 Respaldo de datos del bot de senales (no borrar)"
_mensaje_respaldo = None
_firma_respaldo = None   # (ruta, tamano, mtime) de lo ultimo subido


def _archivos_respaldo():
    return [ARCHIVO_HISTORIAL, ARCHIVO_SENALES_ABIERTAS, ARCHIVO_HISTORIAL_NASDAQ,
            ARCHIVO_HISTORIAL_NASDAQ_R1, ARCHIVO_ESTADO_NASDAQ, ARCHIVO_ESTADO_CAJAS]


def _firma_archivos():
    firma = []
    for ruta in _archivos_respaldo():
        try:
            st = os.stat(ruta)
            firma.append((ruta, st.st_size, st.st_mtime_ns))
        except OSError:
            pass
    return tuple(firma)


def _canal_respaldo():
    if DISCORD_CHANNEL_ID_RESPALDO:
        return client.get_channel(DISCORD_CHANNEL_ID_RESPALDO)
    return _canal


def _es_mensaje_respaldo(mensaje):
    return mensaje.author == client.user and mensaje.content.startswith(MARCA_RESPALDO)


async def _restaurar_respaldo():
    """Al arrancar: busca el mensaje de respaldo (fijados y luego historial reciente) y
    recupera los archivos que falten en el disco (deploy nuevo)."""
    global _mensaje_respaldo, _firma_respaldo
    canal = _canal_respaldo()
    if not RESPALDO_DISCORD_ACTIVO or canal is None:
        return
    try:
        async for mensaje in canal.pins(limit=50):
            if _es_mensaje_respaldo(mensaje):
                _mensaje_respaldo = mensaje
                break
        if _mensaje_respaldo is None:
            async for mensaje in canal.history(limit=2000):
                if _es_mensaje_respaldo(mensaje):
                    _mensaje_respaldo = mensaje
                    break
    except discord.HTTPException as e:
        print(f"No se pudo buscar el respaldo en Discord: {e}")
        return
    if _mensaje_respaldo is None:
        print("Sin respaldo previo en Discord: se creara en cuanto haya datos.")
        return
    destinos = {os.path.basename(r): r for r in _archivos_respaldo()}
    recuperados = []
    for adjunto in _mensaje_respaldo.attachments:
        destino = destinos.get(adjunto.filename)
        if destino is None or os.path.isfile(destino):
            continue  # reinicio sin deploy: manda el archivo local
        try:
            contenido = await adjunto.read()
            temporal = f"{destino}.tmp"
            with open(temporal, "wb") as f:
                f.write(contenido)
            os.replace(temporal, destino)
            recuperados.append(adjunto.filename)
        except (discord.HTTPException, OSError) as e:
            print(f"No se pudo recuperar {adjunto.filename} del respaldo: {e}")
    if recuperados:
        _cargar_senales_abiertas()
        _cargar_estado_nasdaq()
        print(f"Respaldo recuperado de Discord: {', '.join(recuperados)}.")
    _firma_respaldo = _firma_archivos()


def _texto_respaldo():
    lineas = [MARCA_RESPALDO]
    stats = _calcular_estadisticas_historial()
    if stats and stats["total"]:
        lineas.append(f"Oro: {stats['wins']} WIN / {stats['losses']} LOSS / {stats['timeouts']} TIMEOUT "
                      f"({stats['resultado_r']:+.2f}R)")
    for nombre, fn in (("Nasdaq zona de ruido", _estadisticas_nasdaq), ("Nasdaq R1", _estadisticas_nasdaq_r1)):
        try:
            st = fn()
        except Exception:
            st = None
        if st:
            lineas.append(f"{nombre}: {st['n']} operaciones, acierto {st['acierto']:.0f}%")
    lineas.append(f"Actualizado: {hora_madrid()}")
    return "\n".join(lineas)


async def _subir_respaldo():
    """Si algun archivo cambio, actualiza el mensaje de respaldo (lo crea y lo fija la
    primera vez). Si falla, se reintenta en el proximo ciclo."""
    global _mensaje_respaldo, _firma_respaldo
    canal = _canal_respaldo()
    if not RESPALDO_DISCORD_ACTIVO or canal is None:
        return
    firma = _firma_archivos()
    if not firma or firma == _firma_respaldo:
        return
    try:
        contenido = await asyncio.to_thread(_texto_respaldo)
        archivos = [discord.File(r, filename=os.path.basename(r)) for r, _, _ in firma]
        if _mensaje_respaldo is not None:
            _mensaje_respaldo = await _mensaje_respaldo.edit(content=contenido, attachments=archivos)
        else:
            _mensaje_respaldo = await canal.send(content=contenido, files=archivos)
            try:
                await _mensaje_respaldo.pin()
            except discord.HTTPException as e:
                print(f"No se pudo fijar el mensaje de respaldo (dale al bot el permiso "
                      f"'Fijar mensajes' / 'Gestionar mensajes'): {e}")
        _firma_respaldo = firma
    except (discord.HTTPException, OSError) as e:
        print(f"No se pudo guardar el respaldo en Discord: {e}")


@tasks.loop(minutes=5)
async def respaldo_periodicamente():
    await _subir_respaldo()


# ---------------------------------------------------------------------------
# MINI SERVIDOR WEB (para hosts gratuitos tipo Render + UptimeRobot)
# ---------------------------------------------------------------------------

def iniciar_servidor_web():
    puerto = int(os.environ.get("PORT", 8080))

    rutas_api = {"/api/caja/hoy": caja_api_hoy, "/api/avisos": caja_api_avisos}

    class Handler(BaseHTTPRequestHandler):
        def _json(self, codigo, datos):
            cuerpo = json.dumps(datos, ensure_ascii=False, default=str).encode()
            self.send_response(codigo)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def do_GET(self):
            ruta = self.path.split("?")[0]
            if ruta in rutas_api:
                if not os.environ.get("API_TOKEN"):
                    return self._json(503, {"error": "API desactivada (falta API_TOKEN)"})
                if not _api_autorizada(self.headers.get("Authorization")):
                    return self._json(401, {"error": "token incorrecto"})
                try:
                    return self._json(200, rutas_api[ruta]())
                except Exception as e:
                    print(f"API: error en {ruta} ({_sin_secretos(e)})")
                    return self._json(500, {"error": "error interno"})
            self.send_response(200)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Bot de senales ICT XAU/USD activo")

        def do_HEAD(self):
            self.send_response(200)
            self.send_header("Content-type", "text/plain")
            self.end_headers()

        def log_message(self, format, *args):
            pass

    servidor = ThreadingHTTPServer(("0.0.0.0", puerto), Handler)
    servidor.serve_forever()


# ---------------------------------------------------------------------------
# EVENTOS DEL BOT DE DISCORD
# ---------------------------------------------------------------------------

@tasks.loop(minutes=INTERVALO_REVISION_MINUTOS)
async def revisar_periodicamente():
    # revisar_senal() hace peticiones de red (bloqueantes) -- lo mandamos a
    # un hilo aparte para no congelar la conexion del bot con Discord
    await asyncio.to_thread(revisar_senal)


@tasks.loop(minutes=INTERVALO_REVISION_MINUTOS)
async def revisar_nasdaq_periodicamente():
    # Independiente del horario y de la pausa del oro: funciona en la sesion
    # de Wall Street (lun-vie 09:30-16:00 NY) y solo pide datos a las :00/:30.
    try:
        await asyncio.to_thread(revisar_nasdaq)
    except Exception as e:
        print(f"Nasdaq: error inesperado ({_sin_secretos(e)})")


# [V3 -- agregado] Tareas periodicas de correlacion via Alpaca. Cada una ya
# se auto-desactiva por dentro si ALPACA_API_KEY/ALPACA_SECRET_KEY no estan
# configuradas (no rompen nada si no se usan).
@tasks.loop(minutes=1)
async def revisar_caja_periodicamente():
    # Cajas de USTEC: la 📦 pide velas cada minuto de 09:45 a 10:05 NY y luego cada
    # 5 min mientras haya operacion; la 🌙, al cierre de cada vela de su ventana y
    # cada 5 min con operacion abierta. Fuera de eso no piden nada.
    for revisar in (revisar_caja_apertura, revisar_caja_factores, revisar_caja_noche):
        try:
            await asyncio.to_thread(revisar)
        except Exception as e:
            print(f"Caja USTEC: error inesperado ({_sin_secretos(e)})")
    # Si cambio algo (aviso, operacion, resultado), se guarda y se sube al respaldo al momento,
    # para que un redeploy justo despues no lo pierda.
    if await asyncio.to_thread(_guardar_estado_cajas):
        await _subir_respaldo()


@tasks.loop(minutes=30)
async def revisar_dolar_periodicamente():
    await asyncio.to_thread(revisar_dolar_maximo_semanal)


@tasks.loop(minutes=INTERVALO_ORO_MINUTOS)
async def revisar_estado_oro_periodicamente():
    await asyncio.to_thread(revisar_estado_oro)


@tasks.loop(minutes=2)
async def revisar_liquidez_spy_periodicamente():
    await asyncio.to_thread(revisar_liquidez_spy)


_arranque_anunciado = False


@client.event
async def on_ready():
    # on_ready se dispara de nuevo en cada reconexion con Discord: el mensaje
    # de arranque y la vista persistente solo se registran la primera vez.
    global _canal, _arranque_anunciado
    _canal = client.get_channel(DISCORD_CHANNEL_ID)

    print(f"Bot conectado como {client.user}. Hora Madrid: {hora_madrid()}")

    if _arranque_anunciado:
        return
    _arranque_anunciado = True
    client.add_view(VistaMonitor())  # para que el boton siga vivo tras reinicios
    # Antes de arrancar los bucles: recuperar los historiales si el disco viene
    # vacio (cada deploy en Northflank empieza de cero).
    await _restaurar_respaldo()
    _cargar_estado_cajas()

    if _canal is not None and not ORO_ACTIVO:
        await _canal.send(
            content=("**Bot de señales iniciado -- solo la caja de USTEC** (📦 tarde y 🌙 noche).\n"
                     "Las señales del oro están en pausa. Botones de abajo o `!USTEC` para tus operaciones."),
            view=VistaMonitor())
    elif _canal is not None:
        await _canal.send(
            content=(
                "**Bot de senales ICT XAU/USD iniciado.**\n"
                f"Vigilando con velas reales ({GRANULARIDAD}), filtradas por la "
                f"tendencia del dia y confirmadas por RSI. Te aviso solo cuando "
                f"detecte algo confirmado -- y puedes presionar los botones de abajo "
                f"para revisar el estado o ver las estadisticas (tambien con !stats y !USTEC)."
                + ("\n📈 Y en prueba: **Nasdaq (USTEC), zona de ruido** -- avisos de 15:30 a 22:00 "
                   "Madrid (sesion de Wall Street)." if NASDAQ_ACTIVO else "")
                + ("\n📊 Y **Nasdaq R1** (solo compras): 3 velas M15 por encima del R1, SL 0,2 % / TP 0,5 %."
                   if NASDAQ_ACTIVO and NASDAQ_R1_ACTIVO else "")
            ),
            view=VistaMonitor()
        )
    else:
        print("ATENCION: no se encontro el canal -- revisa DISCORD_CHANNEL_ID.")

    if ORO_ACTIVO and not revisar_periodicamente.is_running():
        revisar_periodicamente.start()
    if NASDAQ_ACTIVO and not revisar_nasdaq_periodicamente.is_running():
        revisar_nasdaq_periodicamente.start()
    if RESPALDO_DISCORD_ACTIVO and not respaldo_periodicamente.is_running():
        respaldo_periodicamente.start()
    if CAJA_AVISOS_ACTIVO and not revisar_caja_periodicamente.is_running():
        revisar_caja_periodicamente.start()

    # [V3 -- agregado] Arranca las tareas de correlacion junto a la principal.
    for tarea_v3 in (revisar_dolar_periodicamente, revisar_estado_oro_periodicamente,
                      revisar_liquidez_spy_periodicamente):
        if ORO_ACTIVO and not tarea_v3.is_running():
            tarea_v3.start()


@client.event
async def on_message(message):
    # Ignorar los propios mensajes del bot (y los de otros bots) para no
    # entrar en bucle.
    if message.author.bot:
        return

    contenido = message.content.strip().lower()
    if contenido in ("!ustec", "!nasdaq"):
        try:
            embed = await asyncio.to_thread(generar_reporte_ustec)
            await message.channel.send(embed=embed)
        except Exception as e:
            print(f"Error con !USTEC ({_sin_secretos(e)})")
        return
    if contenido in ("!ctrader_test", "!ctrader"):
        try:
            texto = await asyncio.to_thread(generar_texto_ctrader)
            await message.channel.send(content=texto[:1900])
        except Exception as e:
            print(f"Error con !ctrader_test ({_sin_secretos(e)})")
        return
    if contenido in ("!caja_test", "!cajatest"):
        try:
            for embed in await asyncio.to_thread(generar_reporte_caja):
                await message.channel.send(embed=embed)
        except Exception as e:
            print(f"Error con !caja_test ({_sin_secretos(e)})")
        return
    if contenido not in ("!stats", "!estadisticas", "!estadísticas"):
        return

    try:
        embed = await asyncio.to_thread(generar_reporte_estadisticas)
        await message.channel.send(embed=embed)
    except Exception as e:
        print(f"Error generando/enviando las estadisticas ({e})")
        try:
            await message.channel.send(content=f"Hubo un error generando las estadisticas: {e}")
        except Exception:
            pass


# ---------------------------------------------------------------------------
# PROGRAMACION
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    _cargar_senales_abiertas()
    _cargar_estado_nasdaq()
    threading.Thread(target=iniciar_servidor_web, daemon=True).start()
    faltan = [n for n, v in (("DISCORD_BOT_TOKEN", DISCORD_BOT_TOKEN), ("DISCORD_CHANNEL_ID", DISCORD_CHANNEL_ID),
                                ("TWELVE_DATA_API_KEY", TWELVE_DATA_API_KEY)) if not v]
    if "DISCORD_BOT_TOKEN" in faltan or "DISCORD_CHANNEL_ID" in faltan:
        raise SystemExit(f"Faltan variables de entorno obligatorias: {', '.join(faltan)} (ver .env.example).")
    if faltan:
        print(f"AVISO: falta {', '.join(faltan)}; las funciones que la usan no tendran datos.")
    client.run(DISCORD_BOT_TOKEN)
