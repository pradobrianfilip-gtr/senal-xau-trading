# CLAUDE.md — senal-xau-trading (bot de señales XAU/USD en M15)

Este archivo es la **memoria del proyecto**. Claude lo lee al empezar cada sesión.
Regla principal: **cada cambio de código que tome una decisión nueva se refleja
aquí en el mismo commit** (sección "Decisiones" y/o "Historial de cambios").
El usuario no debería tener que repetir nada que ya esté escrito aquí.

## Cómo trabajar en este repo

- Idioma: todo en **español** (conversación, comentarios, mensajes de Discord, commits).
- **Respuestas cortas y concretas** (pedido del usuario el 2026-10-22): lo esencial, sin rodeos.
- **No volver a sugerir el stop loss** en las cajas (pedido del usuario el 2026-11-24): opera sin stop por decisión
  propia, con su experiencia de la prueba 1 (85 operaciones). Se respeta y no se recomienda más.
- Antes de cambiar algo, leer este archivo completo y respetar las decisiones vigentes.
- Si una petición nueva contradice una decisión anterior, **preguntar** antes de cambiarla
  y, si se confirma, actualizar la decisión aquí (no borrar el historial).
- Flujo de trabajo: los cambios se hacen en la rama `claude/code-review-audit-wx91q6`, se
  abre un PR contra `main` y **el usuario hace el merge**. Nunca push directo a `main`.
- Tras cada merge: **redeploy manual en Northflank** (avisar siempre al usuario).

## Objetivo del bot

Bot de señales **solo técnico** para **XAU/USD** en velas de **15 minutos (M15)**, que
publica en **Discord** y corre en **Northflank**. Desde el 2026-10-08 lleva además, en
prueba, dos estrategias para el **Nasdaq (USTEC)**: la "zona de ruido" (desde el 2026-10-08) y la
"R1" de solo compras (desde el 2026-10-09) (ver Decisiones).

Forma parte de una **escalera de temporalidades** con otros dos bots del usuario:

| Bot | Repo | Temporalidad | Despliegue |
|---|---|---|---|
| ATLAS | `BOT_ATLAS` | M5 (señales) + M15 (solo confirma) | Northflank |
| **Señales** | `senal-xau-trading` | **M15** | **Northflank** |
| Fusión | `xauusd-fusion-render` | M30 | Render |

Funciones: estructura (BOS/CHoCH), EQH/EQL, FVG, barridos de liquidez, patrones
chartistas (Doble Techo/Suelo, HCH, banderas/banderines), RSI, ATR, score de confianza,
multi-timeframe (H1/H4/D1), seguimiento WIN/LOSS con aviso en Discord, `!stats` y botón
de consulta del estado.

## Decisiones (vigentes)

Formato: `AAAA-MM-DD — decisión — motivo`.

- 2026-12-30 — **Caja 📦: aviso de factores a las 17:15 de su gráfico** (`revisar_caja_factores`, `_caja_factores`,
  `CAJA_FACTORES_ACTIVO = True`): al cerrar la **9.ª vela** (la de las 17:00, contando la de la caja de las 15:00 como la
  1.ª) sale "📦🔴/🟢 SELL/BUY · 17:15 · vela 9" con el sentido de su **color** (el factor que manda) y la línea
  "🔴 9.ª · 🟢 16:30 · 🟢 ruptura → manda la 9.ª / todo a favor / a favor / solo la 9.ª" (16:30 = cierra fuera y mide el
  doble; ruptura = la mayor vela de 15:15 a 16:45 que cierra fuera de la caja y mide al menos lo que la caja; ➖ = no
  marca) y "Decides tú · TP 70 pts desde tu entrada". Sale todos los días laborables, haya o no entrada a las 16:45, y
  no lleva seguimiento de TP. **La entrada de las 16:45 no cambia.** Motivo: el 28/12 y el 29/12 la 9.ª marcó el
  sentido bueno contra la vela de las 16:30. 48 días del NQ (entrada a las 17:15, TP 70, cierre 23:00): color de la
  9.ª 77 % TP y +266 pts; 16:30 77 % y −1.113; mayor ruptura 78 % y −724; "vuelve y cruza la caja" 6 días, 50 %;
  que coincidan los factores no mejora — decisión del usuario (prioridades: 9.ª > 16:30 > ruptura; versión corta).
- 2026-12-28 — **Botón 📦 Caja** junto a 📊 Estadísticas y 📈 USTEC (`generar_estadistica_caja`): la regla de la caja
  (sin stop, TP 70, últimos 60 días del NQ, misma simulación que `!caja_test`, sin el 2.º factor) por 📦 tarde, 🌙
  noche y total: operaciones, ganadoras, en pérdida (ganadora = cierra en positivo), % de acierto y € (con el lote de
  `_caja_lote`) y puntos. Sale en el mensaje de botones que manda el bot al arrancar (tras el redeploy) — decisión del
  usuario ("lo mismo del botón de estadística con el de la caja").
- 2026-12-28 — **`!caja_test` en un solo mensaje** (`generar_reporte_caja`): título con el periodo, resumen por caja
  (📦/🌙: operaciones, ✅ TP, ⏹️ cierres sin TP, puntos y €) y total; una fila por semana de lunes a viernes (✅ / ⏹️ /
  ➖ sin entrada / ⏳ abierta); la lista de los cierres sin TP (día, BUY/SELL, hora, puntos) y "👤 Tú" (días con señal,
  en la misma dirección, distintos y días sin señal del bot). Ya no compara con stop (`CAJA_STOPS = ("sin stop",)`) ni
  muestra el rango de cada caja ni la hora de los días con TP. Sigue sin incluir el 2.º factor. Los avisos en vivo no
  cambian (el usuario: "déjalo como está de momento") — decisión del usuario ("muéstrame cómo se vería… sí").
- 2026-12-13 — **Secretos solo en variables de entorno** (tarea de seguridad del usuario): revisados los archivos y
  todo el historial de git sin mostrar valores; no hay claves reales en el repositorio (los valores por defecto de
  `TWELVE_DATA_API_KEY`, `ALPACA_*` eran textos de ejemplo "PON_AQUI…").
  Ahora no tienen valor por defecto (vacío) y `_clave()` dice si están configuradas; al arrancar, si faltan
  `DISCORD_BOT_TOKEN` o `DISCORD_CHANNEL_ID` el bot se para con un mensaje que solo da los nombres. Para pruebas en local,
  `.env` (copia de `.env.example`, solo nombres) se carga con `_cargar_env_local()` sin pisar las variables de
  Northflank. `.gitignore` y `.dockerignore` excluyen `.env`, credenciales y `__pycache__/` (que dejó de versionarse)
  — decisión del usuario.
- 2026-12-06 — **Avisos de las cajas cortos, con precio y "entra ya a mercado"**: título con lo esencial
  ("📦🟢 BUY · 16:50", "🌙🔴 SELL · 04:15 · regla", "🌙🟢 BUY · 02:45 · 2.º factor"), una línea con el motivo,
  "⚡ **Entra ya a mercado** · TP ±70 pts desde tu entrada (≈ €)" y "Ref. NQ: entrada → TP · sin stop · cierre
  23:00/15:00". TP y cierre en una línea con los precios (`_precio`, formato 27.356,75). A las 02:00 un solo aviso de la
  noche (regla sin vela decisiva + lo que marca la 8.ª vela); la espera del 2.º factor ya no sale aparte. Las reglas no
  cambian. El usuario: "quiero algo más corto, óptimo y claro"; "añade el precio de entrada"; "prevalece entrar en el
  momento siempre" (los precios son del NQ, solo referencia: se entra al momento y el TP se cuenta desde su
  entrada) — decisión del usuario.
- 2026-12-06 — **Las cajas conservan la memoria entre redeploys** (opción A: respaldo en Discord):
  `_guardar_estado_cajas` escribe en `cajas_estado.json` (`ARCHIVO_ESTADO_CAJAS`) el estado de 📦, 🌙 y 2.º factor
  (caja, avisos ya mandados, operación abierta y resultado) y los últimos 100 avisos de la app; cada vez que cambia
  se sube al momento al mensaje fijado de respaldo. Al arrancar (`_cargar_estado_cajas`, tras `_restaurar_respaldo`)
  se recupera: sigue las operaciones abiertas hasta su TP o cierre y no repite avisos. Antes, un redeploy después de
  la ventana de decisión (p. ej. a las 18:00 con una 📦 abierta) perdía el aviso del TP/cierre y la app perdía su
  historial. Probado simulando redeploys con una 📦 y un 2.º factor abiertos — decisión del usuario (eligió la A frente
  a un volumen de Northflank o una base de datos externa).
- 2026-12-03 — **cTrader apagado: las cajas vuelven a Yahoo** (`CTRADER_ACTIVO = False`): la app de cTrader no
  autenticaba ("CH_CLIENT_AUTH_FAILURE: wrong random id", el usuario escribió al soporte). Sin aviso "⚠️ cTrader no
  responde"; `!ctrader_test` dice que está apagado. El código se queda para encenderlo cuando cTrader funcione. Las
  reglas de las cajas no cambian — decisión del usuario ("quita el mensaje y volvemos a como estábamos, con Yahoo").
- 2026-12-03 — **`!USTEC` ya no muestra la prueba 2.0** (`USTEC_MOSTRAR_PRUEBA_2 = False`): solo el total de la
  prueba 1 (cerrada). Las filas `prueba = 2.0` siguen en `operaciones_ustec.csv` como historial. Cuando empiece la
  **prueba 2 de verdad**, el usuario lo dirá y se mostrará la nueva — decisión del usuario ("quita esta estadística;
  cuando comencemos la verdadera prueba número dos te digo").
- 2026-12-03 — **Velas de las cajas en tiempo real desde cTrader (USTEC de la cuenta del usuario)**
  (`_velas_caja` → `_velas_ctrader`, cTrader Open API por WebSocket JSON, `websocket-client`): si están
  `CTRADER_CLIENT_ID`, `CTRADER_CLIENT_SECRET` y `CTRADER_ACCESS_TOKEN` (Northflank, secretos), las cajas 📦/🌙 y
  `!caja_test` usan las velas M15/M5 de **USTEC** de su cuenta demo de cTrader (sin retraso, solo velas cerradas; la
  primera cuenta demo del token o la de `CTRADER_CUENTA`; símbolo `CTRADER_SIMBOLO`, por defecto USTEC). Si cTrader
  falla, se sigue con el NQ de Yahoo y se avisa **una vez** en Discord ("⚠️ USTEC -- cTrader no responde"). Comando
  **`!ctrader_test`**: cuenta, símbolo y últimas velas frente a Yahoo. El token de acceso caduca (~30 días): se
  regenera en Playground y se cambia en Northflank (sin refresco automático, para no guardar tokens en Discord).
  Desde el entorno de Claude no se pudo probar (puerto 5036 bloqueado); probado con un servidor simulado — decisión
  del usuario (elige cTrader, gratis, frente a MetaApi ~10 €/mes; motivo: el retraso de Yahoo, p. ej. 24/11).
  Primer intento en vivo (03/12): "CH_CLIENT_AUTH_FAILURE: wrong random id" (Client ID mal copiado): las claves se
  limpian de comillas/espacios/caracteres invisibles (`_limpiar_clave`) y `!ctrader_test` muestra, si falla, la
  longitud y el inicio de cada variable (sin enseñar las claves).
- 2026-12-03 — **Caja 🌙, 2.º factor: también la "ruptura de estructura"** (`_caja_ultimos_swings`,
  `CAJA_SWING_VECINAS = 1`): además del cierre de confirmación fuera de la caja en el sentido de la 8.ª vela, el aviso
  aparte sale con la primera vela (01:45–05:00) que **cierra por encima del último máximo o por debajo del último
  mínimo** de la noche (desde la vela de la caja; máximo/mínimo = vela más alta/baja que la anterior y la siguiente,
  confirmado al cerrar la siguiente), **en el sentido de la ruptura, sea cual sea el de la 8.ª vela**; lo que llegue
  antes (en la misma vela manda el cierre fuera de la caja). Aviso "… (2.º factor: ruptura de estructura)". El
  usuario: "ruptura de estructura es romper el último máximo o mínimo"; eligió la versión C (cualquier sentido) con 1
  vecina. 60 noches del NQ (sin stop, TP 70): factor sin ruptura 26 ops, 22 TP, +614 pts; con ruptura 46, 38 TP,
  +1.302 pts (28 por ruptura). Con 2 o 3 vecinas sale peor (+505 / +551): resultado poco estable, a revisar con los
  datos de USTEC (cTrader). La regla de la vela decisiva no cambia — decisión del usuario.
- 2026-12-02 — **El aviso de entrada de las cajas ya no muestra la línea "💰 Cuenta ≈ … · lote …"**
  (`CAJA_MOSTRAR_CUENTA = False`): era de la prueba 2.0, ya cerrada. El TP en € sigue con el lote de `_caja_lote`. Cuando
  el usuario diga que empieza la **prueba nueva de la caja**, se arranca entonces (cuenta, lote y registro nuevos) y
  se vuelve a encender — decisión del usuario ("quítala del aviso; cuando yo te diga que comenzamos con la prueba nueva
  de caja, la comenzamos").
- 2026-11-25 — **Caja 🌙: "2.º factor" de la 8.ª vela, aviso aparte (la regla de la vela decisiva NO cambia)**
  (`_caja_decidir_ocho`, estado `_caja_noche8`): la vela de la **01:45** marca el sentido (su color, o su lado si ya es
  decisiva); si no convence, el bot avisa "🧭 la 8.ª vela marca BUY/SELL" y espera un **cierre de confirmación**: la
  primera vela de ese color que cierre fuera de la caja por ese lado (sin mínimo de tamaño) hasta las 05:00 → aviso
  "🌙🔴/🟢 USTEC -- SELL/BUY (2.º factor: 8.ª vela)" con su TP y su seguimiento (🌙🧭). Si coincide con la vela
  decisiva (misma vela y sentido), solo sale el aviso de la regla. **El usuario decide** cuál toma. El usuario: "después
  de ocho velas, la octava determina mucho, es la que nos dirige; si no te convence deja que fluya y espera un cierre
  de confirmación en el mismo sentido o una ruptura de estructura" — "es como un doble factor, agrégalo junto con lo
  de la regla actual, tú me lo envías y yo determino". 60 noches del NQ (sin stop, TP 70): regla actual 23 ops, 19 TP,
  +330 pts; 8.ª vela 27 ops, 23 TP, +684 pts. 24→25/11: la regla no entró (la vela de las 02:00, roja y por debajo,
  medía 66 pts frente a una caja de 167) y el 2.º factor da SELL a las 02:15 ✅ TP. La "ruptura de estructura" queda
  sin programar hasta definirla (p. ej. romper el último máximo/mínimo de la noche). No está en `!caja_test` ni en la
  API de la app (sus avisos sí salen en `/api/avisos`, como "noche") — decisión del usuario.
- 2026-11-23 — **API de solo lectura para la app de iPhone** (`ustec-caja-ios`): `GET /api/caja/hoy`
  (estado de las cajas 📦/🌙: esperando_caja / caja_marcada / sin_entrada / entrada / cerrada, con
  máximo, mínimo, BUY/SELL, entrada, TP y resultado; y la cuenta: saldo, lote, € del TP) y `GET
  /api/avisos` (los últimos 100 avisos de las cajas que salieron a Discord). En el mismo servidor de
  salud (`PORT`), con `Authorization: Bearer <API_TOKEN>`; **sin `API_TOKEN` la API está apagada**
  (503). No cambia ninguna regla ni ningún aviso. Todo en memoria: tras un redeploy los avisos
  empiezan de cero — decisión del usuario ("4. Sí").
- 2026-11-20 — **Oro en pausa: el bot solo lleva la caja de USTEC** (`ORO_ACTIVO = False`): no arrancan
  `revisar_periodicamente` (FVG experimental y seguimiento de sus señales), "ORO -- estado", el dólar ni la
  liquidez del SPY; el mensaje de arranque dice "solo la caja de USTEC". Con `True` vuelve todo. ATLAS también se
  pausa entero (lo para el usuario en Northflank). Fusión (guardián y boletín) sigue. El usuario: "vamos a pausar
  la mayoría y vamos a dar atención a USTEC caja" — decisión del usuario.
- 2026-11-20 — **Caja 🌙: entrada con la primera "vela decisiva" entre la 01:45 y las 05:00 de su gráfico**
  (`_caja_decisiva`, `CAJA_DECISIVA_MULT = 1.0`, `CAJA_NOCHE_VENTANA`): la vela tiene que **cerrar fuera de la caja
  por el lado de su color** (verde por encima del máximo → BUY, roja por debajo del mínimo → SELL) y **medir al
  menos lo que la vela de las 22:45**; entrada a su cierre. Velas dentro de la caja, de color contrario al lado
  (p. ej. verde pero por debajo, el 20/11) o pequeñas → se espera a la siguiente; sin ninguna hasta las 05:00, no
  se opera. Sustituye la vela de la 01:45 con el doble + el color de la de las 02:00 (18/11). El usuario: "si veo
  que las velas están dentro de la caja y ninguna rompe, espero a que rompa alguna y cumpla con el potencial de
  la vela". 60 noches del NQ (sin stop, TP 70): antes 47 operaciones, 32 TP, −115 pts; ahora 22, 19 TP, +963 pts
  (con el doble: 5 de 5, +350). 20/11: SELL a las 03:15 ✅ (la regla anterior dio BUY). La 📦 no cambia (la misma
  idea gana menos que su regla actual: +977 frente a +1.239 pts) — decisión del usuario.
- 2026-11-19 — **Caja 📦: la 2.ª oportunidad exige que la vela M5 cierre al menos 5 pts fuera de la caja**
  (`CAJA_MARGEN_M5 = 5`). El 19/11 la vela de las 16:30 midió el doble pero cerró dentro; la primera M5 de la
  vela de las 16:45 cerró solo 2,5 pts por encima → BUY, y el Nasdaq cayó ~1.200 pts. Con el margen sale SELL
  a las 16:55 (M5 de las 16:50) y TP. 50 días del NQ (sin stop, TP 70): sin margen 37 TP / neto +274 pts; con
  5 pts 36 TP / +1.193 pts (la mejora viene casi toda de ese día). Alternativa B ("sentido de la vela de las
  16:45", como la 🌙): +675 pts. El usuario eligió la A — decisión del usuario.
- 2026-11-18 — **Lote de la prueba 2.0 según la cuenta**: **0,3 lotes** (día y noche) mientras la cuenta de
  200 € no se triplique; al llegar a **600 €**, **0,5 lotes**. El saldo lo calcula el bot (`_caja_lote`: 200 € +
  las filas `prueba = 2.0` de `operaciones_ustec.csv`, leído de GitHub cada 10 min) y el aviso de entrada dice
  el lote, los € del TP y la cuenta. Claude lleva las cuentas y avisa al usuario cuando toque el cambio. El
  usuario: "conforme tripliquemos los 200 € … tú sabes en qué momento cambiamos a 0,5" — decisión del usuario.
- 2026-11-18 — **Caja 🌙: si la vela de la 01:45 no confirma, se entra en el SENTIDO de la vela de las 02:00**
  (la que abre a las 02:00 de su gráfico; verde → BUY, roja → SELL; aviso a las **02:15**, al cerrar), aunque el
  precio ya esté fuera de la caja. Sustituye, solo en la 🌙, la 2.ª oportunidad "en cuanto salga de la caja"
  (M5). El usuario, con 3 ejemplos reales (12/11 BUY, 16/11 y 18/11 SELL): "aquí va ir en sentido de lo que
  determine la vela de las 2:00". Con la versión anterior el 16/11 y el 18/11 salían BUY y perdían (−300 /
  −262 pts); con esta, los tres TP. Mes de datos del NQ (20/10–18/11, sin stop, TP 70): 21 noches, 16 TP y 5
  cierres a las 15:00 en pérdida (−90 a −241 pts) → ≈ +336 pts. La 📦 sigue con la M5 que sale de la caja
  (pendiente de que el usuario diga si cambia igual) — decisión del usuario.
- 2026-11-18 — **La caja 🌙 se confirma con la 8.ª vela tras la caja: la de la 01:45 de su gráfico** (18:45 NY,
  cierra a las 02:00; aviso hacia las **02:00–02:05**). Si no cierra fuera con el doble, 2.ª oportunidad
  dentro de la vela de las **02:00** (primera M5 que sale de la caja; aviso 02:05/02:10). El usuario: "la
  lectura en la caja de noche fue mala ya que nos saltamos la regla que la confirmación son 8 velas
  adelante a las 2 am"; "el aviso saldría a las 2:05 después de la confirmación de la vela de las 2:00".
  Sustituye la vela de la 01:00 / 01:15 del 2026-11-16. La caja del viernes, con la vela de la 01:45 del
  domingo — decisión del usuario.
- 2026-11-17 — **Prueba 2.0 de la caja** (el usuario: "comenzamos con la prueba 2.0 con lotes 0.5 y siguiendo
  las reglas"): operar con los avisos del bot (regla del PR #40, sin stop, TP 70 pts) en una **cuenta demo
  nueva de 200 €**; reiniciada desde cero el 18/11, tras el PR #42). Sus operaciones van en `operaciones_ustec.csv` con la columna **`prueba` = `2.0`** (vacía =
  prueba 1, cerrada el 13/11 con +1.356,52 € en 85 operaciones); `!USTEC` muestra la 2.0 día a día y la 1
  solo con su total — decisión del usuario.
- 2026-11-17 — **Cajas sin stop** (`CAJA_CON_STOP = False`, el usuario: "quita el stop loss"): los avisos ya no
  llevan stop; la operación sale en el **TP de 70 pts** o en el **cierre forzado** (📦 23:00 de su gráfico, 🌙
  15:00 de su gráfico), y el aviso lo dice. `!caja_test` muestra "sin stop" (la regla) y, para comparar,
  con stop de 0,2 % y al otro lado de la caja. Se le recordó que sus pérdidas grandes (−600 €) fueron
  sin stop — decisión del usuario.
- 2026-11-17 — **Segunda oportunidad dentro de la vela de las 16:45** (el usuario, sobre las imágenes de la
  regla; "yo nunca he dicho nada de las 17:00"): 📦 si la vela de las **16:30** cierra fuera de la caja y
  mide **el doble**, se entra a las 16:45; si no, aviso "⏳ la vela de las 16:30 no confirma" a las 16:45 y
  **durante la vela de las 16:45** se entra **en cuanto salga de la caja**, en ese sentido (el bot lo ve con
  la primera vela **M5** que cierra fuera: aviso a las 16:50 o 16:55); si no sale en toda la vela, "no hay
  entrada". 🌙 igual con la vela de la **01:00** (aviso 01:15) y, si no, dentro de la de la **01:15**. El
  usuario confirmó con la imagen de ejemplo (vela de las 15:00 con mechas, caja de 62 pts) — decisión del usuario.
- 2026-11-16 — **La caja 🌙 se confirma solo con la vela de la 01:00 de su gráfico** (18:00 NY, la
  reapertura tras la pausa diaria) y **un solo aviso a la 01:15**, igual que la 📦 con la vela de las
  16:30 y el aviso de las 16:45 (el usuario: "que la caja dé el aviso a la 01:15"). Las velas de 23:00 a
  23:45 solo se observan; la caja del viernes se confirma con la reapertura del domingo. Si no rompe:
  "esta noche no hay entrada" a la 01:15. Sustituye la ventana "primera ruptura hasta las 05:00" del
  2026-11-15 — decisión del usuario.
- 2026-11-16 — **Aviso "📏 caja marcada"** al empezar a vigilar cada caja (📦 a las 15:15 de su gráfico;
  🌙 a las 23:00 de su gráfico): cuánto mide la vela de la caja y cuánto tiene que medir la ruptura (el doble).
  Motivo: la primera noche (domingo) no llegó nada y el usuario pensó que el bot no había empezado —
  decisión de Claude a petición del usuario ("dale iniciar para ver el día de hoy").
- 2026-11-15 — **Avisos en vivo también de la caja 🌙** (`CAJA_AVISOS_NOCHE_ACTIVO = True`, pedido del
  usuario "desde hoy"): caja de las 22:45 de su gráfico y aviso con la primera vela que la rompa con el
  doble de tamaño hasta las 05:00 (mismo formato que la 📦; "Noche del lunes 16/11"); la caja del
  viernes vale para la reapertura del domingo (como sus operaciones del 19 y 26/10); cierre forzado a
  las 15:00 de su gráfico (08:00 NY); si no hay ruptura, "esta noche no hubo ruptura" a las 05:00 —
  decisión del usuario.
- 2026-11-15 — **Avisos en vivo de la caja 📦 de USTEC** (`CAJA_AVISOS_ACTIVO = True`), **un solo aviso a las 16:45 de su gráfico** (el usuario
  insistió: "el aviso tiene que ser a las 16:45"), con su formato: día, caja, "✅ Confirmación: la vela de
  las 16:30 cerró por encima/debajo de la caja", "✅ Doble: mide el doble que la de las 15:00", "Entra en:
  BUY/SELL", TP +70 pts y stop 0,2 % en puntos desde su entrada y en € con 0,5 lotes; luego ✅ TP / ❌
  stop / ⏹️ cierre a las 23:00 de su gráfico. Si no hay ruptura: "hoy no hay entrada" a las 16:45. Datos: futuro NQ de Yahoo
  (puede ir con unos minutos de retraso) — decisión del usuario.

- 2026-11-15 — **Regla de la caja de USTEC, para pasarla al bot** (definida por el usuario con su
  gráfico del 13/11 y su explicación del 15/11): 📦 caja = **máximo y mínimo de la vela de las 15:00**
  de su gráfico (08:00 NY); **confirma solo la vela de las 16:30** (09:30 NY, apertura), que se ve al
  cerrar a las **16:45** (su "máxima confirmación"; las de 15:15 a 16:15 solo se observan): tiene que
  **cerrar fuera** de la caja y **medir el doble que la vela de las 15:00** (máximo − mínimo). El 15/11, con el
  primer `!caja_test`, el bot compró el 13/11 con la vela de las 15:30 y el usuario aclaró que la
  buena era la venta de las 16:30; objetivo del usuario: **mínimo 30 € por operación**
  (70 pts ≈ 31 € con 0,5 lotes). (Él dice que las 15:00 es "30 min antes de abrir NY", pero en su
  gráfico la vela de las 15:00 son las 08:00 NY, 1 h 30 min antes; manda su gráfico.) 🌙 caja = vela de las **22:45** (15:45 NY) y **la misma lógica** (primera vela
  que cierre fuera y mida el doble que la de la caja) **hasta las 05:00** de su gráfico (22:00 NY);
  el usuario respondió "igual, misma regla" (Claude lo entiende como misma ruptura, misma ventana).
  "El doble" se mide de máximo a mínimo de la vela (el usuario lo dejó a criterio de Claude). Entrada al cierre, **stop 0,2 %**, **TP fijo de
  70 puntos**; lote de referencia 0,5. Paso 1: comando **`!caja_test`** (solo comprobación, sin avisos
  de entrada) con velas M15 del **futuro NQ de Yahoo Finance** (gratis, casi 24 h; de USTEC no hay
  datos gratis); si la regla y los datos encajan con sus operaciones, paso 2: avisos en vivo —
  decisión del usuario.

- 2026-10-29 — **FVG: hasta 5 señales al día** (`FVG_MAX_POR_DIA = 5`, antes 1). El usuario pidió
  mínimo 5 al día; la FVG no da tantas (con tope 1 salían ~2,4 por semana) y ninguna regla que gane
  en el laboratorio da 5 al día, así que se sube el tope: saldrán todas las que cumplan, sin
  rellenar con señales malas (backtest con 3/día: −0,06 / −0,09 / +0,23 R) — decisión del usuario.

- 2026-10-29 — **Nasdaq del bot apartado**: `NASDAQ_ACTIVO = False` y `NASDAQ_R1_ACTIVO = False`
  (zona de ruido y R1 ya no avisan ni piden datos del QQQ; el código y sus historiales se quedan
  para volver a activarlos). Señales se centra **solo en el oro** (FVG experimental). `!USTEC` (las
  operaciones manuales del usuario) sigue funcionando. Motivo: casi no daban avisos y el usuario
  gana más con su propia regla — decisión del usuario.

- 2026-10-09 — **Nasdaq R1, SOLO COMPRAS, EN PRUEBA (demo)** (`NASDAQ_R1_ACTIVO = True`), del
  vídeo de TikTok de @hobbiecode que mandó el usuario: pivotes clásicos con la **sesión de
  ayer del QQQ** (P = (máx + mín + cierre)/3, R1 = 2P − mín); la primera vez en el día que
  **3 velas M15 seguidas** (desde las 09:30 NY) tienen el mínimo por encima del R1 → compra al
  cierre de la tercera (como tarde a las 15:00 NY), **SL −0,2 %** ("30 puntos" con el Nasdaq a
  15.000), **TP +0,5 %** (2,5:1), cierre al final de la sesión si no toca nada; una al día.
  Avisos 📊 (📊🟢 compra, 📊✅ TP, 📊❌ SL, 📊⏹️ cerrar), con una nota si la zona de ruido está
  comprada a la vez. Laboratorio (NAS100, coste 0,8 pb): +0,12 / +0,19 / +0,27 R por operación
  en 2010–15 / 2016–20 / 2026 (pivotes de la sesión; con pivotes del día completo +0,15 /
  +0,30 / +0,41 R y 11/11 años positivos), ~1 por semana, peor caída ~−10 R; gana a "comprar
  siempre a la misma hora" y con 2–4 velas y SL/TP de 0,15–0,30 %. **Las ventas (espejo bajo
  el S1) pierden** (+0,07 / −0,15 / −0,24 R): el usuario decidió solo compras. De los otros
  tres vídeos (vela de las 10:00 NY, primera vela M15 de NY con retesteo, acumulación antes
  de las 09:30) ninguno pasa; "15 de cada 21 días sigue la dirección de la vela de las 10"
  sale un 48–52 % — decisión del usuario.
- 2026-10-08 — **Nasdaq (USTEC) "zona de ruido", EN PRUEBA (demo), conviviendo con la FVG
  del oro** (`NASDAQ_ACTIVO = True`). Estudio *Beat the Market* (Zarattini, Aziz y Barbon,
  2024), versión banda + VWAP, replicada en GitHub (`Chris-ZZX/spy-intraday-momentum`,
  `codecat-ops/zarattini-2024-momentum-spy`…). Reglas: ruido a cada hora = media de
  |cierre a esa hora / apertura − 1| de las 14 sesiones anteriores; UB = máx(apertura, cierre
  de ayer)×(1+ruido), LB = mín(apertura, cierre de ayer)×(1−ruido); solo a las :00/:30 NY
  desde las 10:00, con la vela de 5 min recién cerrada: cierre > máx(UB, VWAP) → comprado,
  < mín(LB, VWAP) → vendido, entre medias → fuera; todo se cierra a las 16:00 NY (22:00
  Madrid). Datos del ETF **QQQ** (Twelve Data); avisos con distancias en % para aplicarlas a
  USTEC: 📈🟢/🔴 entrada con stop de referencia, 📈🔁 mover stop (si cambia ≥ 0,05 %), 📈⏹️
  cerrar con resultado en %. Laboratorio (2026-10-08, NAS100 Oanda 2010–20 y 2026, coste
  0,8 pb): +4,9 / +5,6 / +5,3 % al año sin apalancar, ~4 operaciones por semana, acierto
  ~37 %; las 9 combinaciones de ventana/multiplicador probadas ganan en 2010–15 y 2016–20.
  El **S&P 500 se descartó** (+5,0 / +1,0 / −6,2 %: la ventaja se ha apagado) y también el
  ORB de 5 min (gana solo en algunos años). Margen fino: con un spread de USTEC de más de
  ~3 puntos la ventaja casi desaparece — decisión del usuario.
- 2026-10-06 — **Estrategia FVG del usuario, en modo EXPERIMENTAL** (`ESTRATEGIA_SENALES =
  "fvg"`, para cuenta demo; la lógica clásica queda desactivada y vuelve con `"clasica"`):
  sesgo del día (EMA20 diaria + dirección del día) → FVG a favor sin rellenar en H1 y M30
  (24 h) → entrada al rechazo de un FVG M15 (últimas 4 h). Continuación tras cerrar fuera del
  máximo/mínimo de ayer y giro tras un barrido de esos niveles. SL tras el FVG M15 + 0,5×ATR,
  TP 2R, 07–20 UTC, máx. 5 al día (antes 1 y 3; ver abajo), una a la vez. Es la variante V4 del laboratorio
  (`BOT_ATLAS/backtest`, ronda 4), que **no pasa con costes** (−0,05/−0,10 R en 2012–17 y
  2018–22; +0,23 R en 2026): se deja correr para observarla en vivo — decisión del usuario.
- 2026-10-07 — **FVG: máximo 1 señal al día** (`FVG_MAX_POR_DIA = 1`; como mucho 5 por
  semana; antes 3 al día). Es un tope, no un mínimo: los días sin condiciones no hay señal.
  Backtest con el tope: ~2,4 señales por semana (señal en ~48 % de los días), −0,12 R en
  2012–17, −0,03 R en 2018–22, +0,04 R en 2026 (con 3/día: −0,06 / −0,09 / +0,23 R) —
  decisión del usuario.
- 2026-10-16 — **Estadísticas siempre disponibles**: botón **📊 Estadísticas** junto al de
  monitorear (mismo informe que `!stats`; funciona aunque el bot no tenga el intent *Message
  Content*) y **respaldo del historial en Discord** como en fusión: el disco de Northflank se
  borra en cada redeploy, así que `historial_senales.csv`, `senales_abiertas.json`,
  `historial_nasdaq.csv`, `historial_nasdaq_r1.csv` y `nasdaq_estado.json` se guardan como
  adjuntos de **un mensaje fijado** ("📦 Respaldo de datos del bot de senales (no borrar)") que
  se edita cuando algo cambia (`respaldo_periodicamente`, cada 5 min) y se recuperan al arrancar
  si el disco viene vacío. Necesita el permiso **Fijar mensajes** — decisión del usuario.
- 2026-10-21 — **Comando `!USTEC`** (también `!nasdaq` y botón 📈 USTEC) con las operaciones
  **manuales** del usuario en el Nasdaq (regla de la caja: 📦 apertura y 🌙 noche): una línea por
  día ("Oct21/26: 4 operaciones -- profit 2 · loss 2 · 50 % · −13,34 € (acumulado 76 %)") y el
  total (operaciones, profit/loss, % de acierto, días positivos/negativos, resultado y media por
  día, y desglose apertura/noche). Los datos están en **`operaciones_ustec.csv`** (una fila por
  operación; un grupo sin desglose lleva `operaciones` > 1; columna `prueba`: vacía = prueba 1, `2.0` = prueba 2.0). **Claude añade ahí cada operación que
  el usuario manda** (además de anotarla abajo, en "Pendiente"); el bot lee el archivo de `main`
  en GitHub (repo público), así que se actualiza al aceptar el PR **sin redeploy**; si GitHub no
  responde, usa la copia del despliegue — decisión del usuario.
- 2026-10-06 — **`!stats` como el de ATLAS**: separa la estrategia FVG de la clásica, con
  acierto, Profit Factor, resultado acumulado y drawdown en R, desglose por tipo de evento y
  señales abiertas — decisión del usuario.
- 2026-09-30 — **Temporalidad M15** (`GRANULARIDAD = "15min"`). Escalera ATLAS M5 /
  señales M15 / fusión M30 para que dos bots no analicen la misma temporalidad — decisión del usuario.
- 2026-09-30 — **Score mínimo 70**: por debajo la señal se descarta y **no se envía**
  (antes calculaba "DESCARTADA" pero la mandaba igual) — decisión del usuario.
- 2026-10-04 — **Solo se envían las señales ⭐ PREMIUM** (score ≥ 80, `SOLO_PREMIUM = True`).
  Igual en los tres bots — decisión del usuario.
- 2026-10-05 — **Filtro de tendencia = EMA20 diaria Y dirección del día** (apertura del día
  en hora Madrid vs precio actual) **tienen que coincidir**: ambas alcistas → solo BUY;
  ambas bajistas → solo SELL; si no coinciden ("mixta") no sale ninguna señal. Si una de
  las dos no tiene dato, manda la otra. Se aplica a patrones, banderas, barridos y
  estructura; se quitó el CHoCH contra tendencia. Mismo filtro en los tres bots. Motivo:
  el 05/10 fusión dio BUY y ATLAS SELL a la vez — decisión del usuario.
- 2026-10-05 — El aviso en Discord de cambios del filtro de tendencia **solo lo manda
  ATLAS** (aquí no, para no triplicarlo) — decisión del usuario.
- 2026-10-05 — **Resultado de cada señal en Discord**: ✅ WIN (tocó TP), ❌ LOSS (tocó SL),
  ⌛ TIMEOUT (72 h sin tocar ninguno), como ATLAS — decisión del usuario.
- 2026-10-12 — **Avisos del Nasdaq con niveles de USTEC orientativos**: entrada "a mercado ahora,
  USTEC ≈ X" y SL/TP/stop/resultado también en **puntos de USTEC** (≈, con
  `NASDAQ_RATIO_USTEC_QQQ` = 41,15: USTEC ~30.700 con QQQ 746,10 el 12/10). La zona de ruido
  explica que **no tiene TP** (se sale con 📈⏹️ CERRAR o a las 22:00) y que un stop en el
  bróker conviene ponerlo más lejos (p. ej. 0,2 %). Motivo: el usuario no veía entrada ni TP
  en el aviso — decisión del usuario.
- 2026-10-12 — **"ORO -- estado" una vez por hora** (`INTERVALO_ORO_MINUTOS = 60`, antes 10) y
  solo en el horario operativo (09:00–22:00 Madrid), con los precios redondeados a 2
  decimales. Motivo: salía cada 10 minutos (también de noche) con el precio sin redondear
  (p. ej. 4167.53561) — decisión del usuario.
- 2026-09-30 — **Una API key de Twelve Data por bot** (compartida, la cuota de 800/día se
  agotaba hacia las 21:00 Madrid). La pone el usuario en Northflank — decisión del usuario.

Decisiones técnicas (tomadas por Claude; el usuario puede cambiarlas):

- 2026-09-26 — Solo se analizan **velas cerradas**; cada ruptura/patrón se evalúa una
  sola vez (clave por timestamp) y solo en la vela que **cruza** el nivel.
- 2026-09-26 — Todo error que va a logs o Discord pasa por `_sin_secretos()` (las URLs de
  requests llevan `?apikey=`). Escritura atómica (`_escribir_atomico`) del historial y del
  JSON de señales abiertas.
- Seguimiento WIN/LOSS con velas M15 cerradas: si una vela toca SL y TP a la vez → LOSS
  (no se sabe cuál fue primero). TIMEOUT a las 72 h (`TIMEOUT_HORAS_SEGUIMIENTO`).
- SL = swing opuesto ± 1.2×ATR(14) (`MULTIPLICADOR_ATR_SL`); TP = zona de liquidez
  (EQH/EQL) o ratio 1:2 si no hay.
- Horario operativo 09:00–22:00 Madrid. Pausa de fin de semana: viernes 22:00 → domingo
  12:00 (Madrid). Tope de estructura: 6 señales/día.
- `MULTIPLICADOR_LIQUIDEZ_VOLUMEN = 1.1` (ATLAS usa 0.5).

## Pendiente / ideas

- ~~Redondear el Entry a 2 decimales~~: hecho en "ORO -- estado" (2026-10-12); la FVG ya redondea
  (la lógica clásica, desactivada, no).
- Idea comentada: que ATLAS confirme señales de este bot y de fusión (confirmación entre bots).
- **EN PAUSA (2026-11-24): aviso de "niveles del día" para USTEC y S&P 500** (pedido del usuario; gráfico del
  papel aprobado): a las 14:30 y 22:30 de su gráfico, call wall / put wall / zero gamma (opciones de QQQ y SPY) +
  POC, máx./mín. de ayer y zonas de stops (velas NQ/ES de Yahoo), y en el aviso de entrada una nota si hay un
  "muro" antes del TP de 70 pts; **solo información, no cambia la regla**. Datos de opciones: CBOE bloquea a los
  servidores (Cloudflare), Yahoo trae el open interest a 0 y Nasdaq.com solo responde haciéndose pasar por un
  navegador (descartado). Elegido **MarketData.app, plan Starter (trial)**; el token irá en Northflank (bot
  Señales) como `MARKETDATA_TOKEN`. En pausa hasta que al usuario le llegue el correo de la cuenta.
- Revisar dentro de unas semanas los resultados de la FVG experimental (`!stats`) frente
  al backtest.
- Nasdaq: ~~confirmar que Twelve Data da el QQQ~~ (confirmado el 2026-10-12: llegó el primer
  aviso 📈 VENTA); comprobar el spread real de
  USTEC en el bróker de 15:30 a 22:00 Madrid; comparar `!stats` con el laboratorio
  (+0,02 % por operación de media, unas 4 por semana). Volver a probar el S&P 500 con datos
  nuevos dentro de unos meses.
- Nasdaq R1: comparar `!stats` con el laboratorio (+0,12 a +0,27 R por operación, ~1 por
  semana, acierto ~43 %).
- **Prueba manual del usuario: "📦 Nasdaq 16:30"** (desde 2026-10-11, NO está en el bot). Regla
  (USTEC M15, hora Madrid): marcar máximo/mínimo de la vela de las **15:00**; si la vela de las
  **16:30** cierra **fuera** de ese rango con un cuerpo **≥ 2× el cuerpo medio** de las velas
  anteriores → entrar en esa dirección (compra o venta); **stop 0,2 %**; salir al cierre de la
  **5.ª vela** (~18:00); si no cumple, ese día no se opera. El usuario apunta cada operación
  (fecha, lado, entrada, stop, salida, resultado y si había aviso 📈/📊 a favor) y las manda
  tras 10–15 operaciones. Si van en línea con el laboratorio → añadirla al bot como
  "📦 NASDAQ 16:30". Laboratorio (NAS100 2010–15 / 2016–20 / 2026, coste 0,8 pb): +0,07 /
  +0,28 / +0,79 R por operación (2026 solo 12 operaciones), acierto 45–58 %, ~1 por semana.
  Descartado de su mismo patrón (decisión del usuario tras ver los datos): entrar en la
  ruptura de la vela de las **15:15** (−0,05 / +0,26 / −0,17 R) y cualquier ruptura de la vela
  de las 15:00 sin la confirmación de las 16:30 (la dirección sale ~50 %: el impulso de la
  apertura va igual de fuerte a favor que en contra).
  - **2026-10-12 — OJO CON LA HORA:** el MetaTrader del usuario muestra la **hora del servidor
    = Nueva York + 7 h = Madrid + 1 h** (lo vimos en su captura: móvil 16:28, vela en curso
    17:15). Las horas que dice el usuario son las **de su gráfico**: "vela de las 15:00" = 08:00
    NY (14:00 Madrid) y "vela de las 16:30" = **09:30 NY, la apertura de Wall Street** (15:30
    Madrid). Rehecho con esas horas (stop 0,2 %, 5 velas): vela de apertura con cuerpo ≥ 1,5×
    +0,05 / +0,08 / +0,10 R (≥ 2×: 0,00 / +0,11 / +0,12 R); la entrada A (vela 15:15 del gráfico)
    pierde (−0,13 / −0,09 / −0,13 R). Los +0,07 / +0,28 / +0,79 R de arriba son de la vela de
    las 10:30 NY = **17:30 en su gráfico** (16:30 Madrid), que sale más fuerte.
  - **Registro de la prueba** (cuenta demo de **700 €** según su historial del 15/10, no 200 €;
    USTEC ≈ 0,89 €/punto por lote; con 0,5 lotes un stop de 0,2 % (~60 pts) son ~27 € ≈ 4 % de la
    cuenta → recomendado ≤ 0,2 lotes y **siempre con stop**):

    | Fecha | Vela confirmación (gráfico) | Lado | Operaciones | Resultado |
    |---|---|---|---|---|
    | 2026-10-12 | 16:30 (apertura), cuerpo grande | Venta | 3 (0,5 + 0,3 + 0,3 lotes; la 1.ª antes de la confirmación) | +58,84 € |
    | 2026-10-13 | 16:30 (apertura): vela verde enorme que cierra muy por encima de la caja → **COMPRA** | — (no la tomó) | 2 ventas en la vela de las 16:15, antes de la confirmación | **−57 € entre las dos** (el usuario dice 0,03 lotes; por el valor del punto de su cuenta, ~0,9 €/punto por lote, encaja mejor con 0,3). **Según el usuario la estrategia sí habría servido** (dirección correcta; con su TP de 30 € y margen de 5 velas para entrar); con la regla escrita (entrada al cierre de las 16:30, stop 0,2 %, salida a la 5.ª vela) habría quedado cerca del stop (~−1 R). Lección del usuario: no entrar antes del cierre de la vela de las 16:30 y confiar en la señal. |
    | 2026-10-14 | 16:30 (apertura): según la captura, vela verde de cuerpo normal (no ≥ 2× la media) que cierra por debajo de la caja → **sin señal, día sin operar** con la regla | — | **Compra 0,5** en 30.437,3 por la vela de las **14:30** (leyó mal la hora); la vela de las 15:30 del gráfico (08:30 NY, hora de datos de EE. UU.) bajó ~270 puntos; cerrada en 30.003,9 a las 19:24 (**−434 puntos, sin stop**) | ❌ **−194,98 €**. Lección: operar solo con la vela de las 16:30 del gráfico y **siempre con stop** (con el de 0,2 % habrían sido ~−27 €). |

    Acumulado 📦 hasta el 14/10: **−193,14 €** (+58,84 − 57 − 194,98); las dos pérdidas, por entrar
    fuera de la regla (antes de la confirmación o con la vela equivocada).

    2026-10-15 (cuenta en la regla; ver "misma regla" en la prueba 🌙): 2 ventas de 0,5 antes de la
    confirmación (cerradas a las 16:35, +18,06 €) y 2 compras de 0,5 tras el cierre de la vela de
    las 16:30 (~29.632 → ~29.717, cerradas a las 18:02 = 5.ª vela, +76,08 €) → **+94,14 €**; con
    eso el acumulado 📦 queda en **−99,00 €**. Fuera de la regla: 2 compras de 0,2 a las
    21:38/21:46 (+1,36 €) y una compra de 0,3 el 13/10 a las 22:14 (+0,37 €).

    2026-10-16: **3 ventas** (lotes de 0,2, ya más pequeños): 29.688,3 → 29.681,0 cerrada a las
    16:38 (+1,30 €) y 29.738,3 / 29.723,1 → ~29.651 cerradas a las **17:56 (5.ª vela)** (+15,55 y
    +12,81 €) → **+29,66 €**; acumulado 📦 **−69,34 €**. (La de las 16:38 se cerró antes del cierre
    de la vela de las 16:30, así que probablemente entró antes de la confirmación.)

    2026-10-19: **5 compras** (0,5 + 0,5 + 0,5 + 0,1 + 0,1 = **1,7 lotes a la vez**): 29.507,1 →
    29.578,0 (+31,61 €), 29.586,9 → 29.661,6 (+33,30 €), 29.588,1 → 29.663,2 (+33,48 €), 29.586,2 →
    29.664,0 (+6,94 €), 29.588,2 → 29.670,5 (+7,34 €), cerradas entre las 17:13 y las 17:18 (antes de
    la 5.ª vela) → **+112,67 €** (~+70–80 pts cada una); acumulado 📦 **+43,33 €**. El balance de su
    cuenta subió ese día de 824,82 € a 1.038,26 € (+213,44 €): los ~+100,77 € que no salen en la
    captura son **operaciones de oro** (según el usuario), fuera de esta prueba.

    2026-10-20: la vela de las **16:15** rompió la caja (15:00–15:15, ~29.300–29.410) a la baja y
    vendió en esa vela (**antes de la confirmación**): 2 ventas de 0,1 en 29.216,9 / 29.231,9. La
    vela de las **16:30** fue verde enorme y cerró ~29.440, **por encima** de la caja → la regla
    decía **COMPRA**. Sin stop, mantuvo las ventas hasta la 01:24 del 21/10 (29.772,1 / 29.771,7,
    **~−550 pts**) → ❌ **−97,49 €** (−49,43 y −48,06). Con el stop de 0,2 % (~58 pts) habrían sido
    ~−10 €; la compra de la regla (cierre de las 16:30 → 5.ª vela, ~29.440 → ~29.560) daba ~+120
    pts. Es el mismo error del 13/10 (entrar antes de la confirmación) y del 14/10 (sin stop).
    Acumulado 📦 **−54,16 €**; las pérdidas por saltarse la regla suman −349,47 €
    (13/10 −57, 14/10 −194,98, 20/10 −97,49).

    2026-10-21: **2 compras de 0,1** en 29.716,6 / 29.722,8 → 29.863,4 / 29.869,1, cerradas a las
    18:45 / 18:50 (~+147 pts, después de la 5.ª vela) → ✅ **+26,12 €** (+13,08 y +13,04);
    acumulado 📦 **−28,04 €**. Ese día también 2 ventas de oro (+11,41 y +30,39 €), fuera de la prueba.

    2026-10-22: compra 0,1 29.391,3 → 29.306,1 cerrada a las 17:13 (❌ −7,61 €, −85 pts) y 2 ventas de
    0,1 en 29.261,4 / 29.255,7 → 29.092,0 / 29.095,0 cerradas a las 18:46 (✅ +15,12 y +14,34 €,
    ~+165 pts) → **+21,85 €**; acumulado 📦 **−6,19 €**. Oro ese día: +45,28 €, fuera de la prueba.

    2026-10-23: 2 compras de 0,1 (~28.982 → ~29.063, cerradas a las 18:11) → ✅ **+14,54 €**.
    2026-10-26 (**primer día tras el cambio de hora de Europa**; esta semana su gráfico = Madrid + 2 h):
    no sabía qué vela tomar, hizo la caja en otra hora y vendió 2 × 0,5 en 29.048,2 / 29.044,4 **sin
    stop**, cerradas a las 19:08 en ~29.327 (**~−280 pts**) → ❌ **−250,87 €** (−123,40 y −127,47). Con
    el stop de 0,2 % (~58 pts) habrían sido ~−52 €. Se le aclaró que el gráfico sigue a Nueva York
    (caja 15:00 / confirmación 16:30 **del gráfico** siempre; en Madrid 13:00 / 14:30 del 26 al 30/10).
    2026-10-27: 2 compras de 0,5 (~29.444 → ~29.532, cerradas a las 17:55) → ✅ **+78,94 €**.
    Acumulado 📦 **−163,58 €**; pérdidas por saltarse la regla o sin stop: −600,34 €.
    2026-10-29: **4 ventas** cerradas entre las 16:47 y las 16:49 de su gráfico, justo tras el cierre de
    la vela de las 16:30: **2 de 5 lotes** (29.388,5 / 29.383,5 → 29.370,8 / 29.367,0, ~17 pts: +79,55 y
    +74,16 €) y 2 de 1 lote (29.374,1 / 29.344,9 → 29.332,4 / 29.295,5: +37,47 y +44,39 €) → ✅
    **+235,57 €**; acumulado 📦 **+71,99 €** (primera vez en positivo desde el 26/10). Según el usuario,
    "un día muy productivo y bien leído". **Ojo: 5 lotes** con un stop de 0,2 % (~58 pts) son ~−260 € por
    operación (~15 % de la cuenta cada una). Oro ese día: +96,50 y +30,93 €, fuera de la prueba.
    **Desde el 2/11 (fin del horario de verano en EE. UU.) vuelven las horas de siempre**: su gráfico =
    Madrid + 1 h (caja 15:00 / confirmación 16:30 del gráfico = 14:00 / 15:30 Madrid).
    2026-11-02: 2 compras (0,5 + 0,3) en 28.651,9 / 28.658,1 → 28.709,4 / 28.686,0, cerradas a las 17:22
    → ✅ **+33,12 €**.
    2026-11-03: 2 compras de **1,7 lotes** en 28.181,9 / 28.191,5 → ~28.225, cerradas a las **16:43**
    (antes del cierre de la vela de las 16:30) → ✅ **+118,55 €** (+65,81 y +52,74).
    2026-11-04: 2 compras de 1,7 en 28.404,3 / 28.406,1 → 28.421,3 / 28.429,8, cerradas a las 16:37 (también
    antes del cierre de la vela de las 16:30) → ✅ +61,46 €; y 2 compras de 0,1 en 28.697,5 / 28.691,9
    (nivel del 2/11, así que probablemente abiertas ese día) cerradas el 4/11 a las 16:00 en ~28.275
    **sin stop (~−420 pts)** → ❌ −74,55 €. Después, 2 compras de 0,5 en 28.696,9 / 28.754,9 → 28.808,3 /
    28.759,0, cerradas a las 17:14 / 17:21 → ✅ +51,36 € (+49,54 y +1,82). Día 📦: **+38,27 €**. Acumulado 📦 **+261,93 €**.
    Con 1,7 lotes un stop de 0,2 % (~57 pts) son ~−86 € por operación (~−172 € las dos).
    2026-11-09: 4 compras de 0,5: 27.387,7 / 27.394,5 → 27.412,2 / 27.443,3 cerradas a las 16:36 (antes del
    cierre de la vela de las 16:30; +10,94 y +21,80 €) y 27.588,4 / 27.605,6 → 27.726,0 / 27.745,5 cerradas a
    las 17:15 (~+138 pts; +61,46 y +62,49 €) → ✅ **+156,69 €**. Acumulado 📦 **+418,62 €**. Del 5 al 6/11 no operó.
    2026-11-12: 2 compras de 0,5 en 28.255,3 / 28.265,8 → 28.325,3 / 28.336,9, cerradas a las 17:53 / 17:54
    (~+70 pts) → ✅ **+63,79 €** (+31,64 y +32,15). Acumulado 📦 **+482,41 €**.

    Nota (2026-10-14): con la entrada al cierre de las 16:30, un TP pequeño sube el acierto pero
    pierde en 10 años (TP 0,1 % ≈ 30 pts: 66 % de acierto, −0,05 / −0,04 / +0,08 R); lo que gana
    es dejar correr (5.ª vela: +0,05 / +0,08 / +0,10 R; TP 0,4 % = 2:1: +0,02 / +0,06 / +0,22 R).
    Mejor fijar el TP en puntos/% y no en € (depende del lote).
- **Segunda prueba manual del usuario: "🌙 caja de las 22:45"** (desde 2026-10-13, NO está en el bot).
  **2026-10-15 — según el usuario, 📦 y 🌙 son LA MISMA REGLA aplicada en dos momentos**: marcar
  una caja con una vela y entrar a favor de la vela que la rompe con cuerpo. 📦 = caja de las
  15:00 y confirmación a las 16:30 (apertura de Wall Street); 🌙 = caja de las 22:45 (antes del
  cierre) y ruptura durante la noche. Se evalúan como una sola prueba. Por día (la noche cuenta
  el día en que se cerró): 12/10 +58,84 € · 13/10 −57,00 € · 14/10 −167,58 € (−194,98 + 27,40) ·
  15/10 +138,35 € (+94,14 + 44,21) · 16/10 +73,83 € (+29,66 + 44,17) · 19/10 +190,14 € (+112,67 +
  77,47) · 20/10 −79,65 € (+17,84 🌙 − 97,49 📦) · 21/10 −13,34 € (−39,46 🌙 + 26,12 📦) ·
  22/10 +42,88 € (+21,03 🌙 + 21,85 📦) · 23/10 +14,54 € (📦) · 26/10 −218,26 € (+32,61 🌙 − 250,87 📦) ·
  27/10 +138,19 € (+59,25 🌙 + 78,94 📦) · 29/10 +420,79 € (+185,22 🌙 + 235,57 📦) · 30/10 +105,96 € (🌙) ·
  2/11 +33,12 € (📦) · 3/11 +234,44 € (+115,89 🌙 + 118,55 📦) · 4/11 +111,05 € (+72,78 🌙 + 38,27 📦) · 9/11 +156,69 € (📦) · 11/11 +32,29 € (🌙) · 12/11 +63,79 € (📦) · 13/11 +77,45 € (🌙)
  → **total +1.356,52 €** en 85 operaciones (📦 +482,41 € + 🌙 +874,11 €); su cuenta demo: 700 € →
  2.425,06 € el 13/11 (swap acumulado −50,55 €) (cuadra al céntimo con el historial; la misma cuenta lleva
  también **operaciones de oro** que no cuentan en esta prueba; el 20/10: +43,18, +29,61 y
  +0,32 €). Siguiendo la
  regla completa ganó siempre; las dos pérdidas grandes, por entrar antes de la confirmación o
  con la vela equivocada.
  **2026-10-15 — plan del usuario:** hacer **~100 operaciones** con la regla y valorar el
  laboratorio solo con los **últimos 4 años** (2022–2026: el Nasdaq de antes tenía otras empresas
  y otra volatilidad). Datos gratuitos de 2022–2025 no encontrados (solo muestras de 2026 en
  GitHub y NQ 1 min jul–oct 2026 en `Chief-rich/nasdaq100-data`); opciones: que el usuario exporte
  USTEC M15 desde MetaTrader 5 de escritorio (datos de su bróker, con su hora) o que suba el CSV de
  Kaggle "NQ Futures 1min Bar 2022-2025". En el laboratorio la regla funciona en la
  apertura (+0,05 / +0,08 / +0,10 R) y no en el cierre (ninguna versión nocturna pasa).
  Hora de su gráfico: vela de las **22:45** = 15:45 NY (última media hora antes del cierre de
  Wall Street); caja con esa vela (y las siguientes) y ruptura con cuerpo durante la noche →
  entrar a favor. Ejemplos del usuario: 8, 9 y 12/10 (dos al alza y uno a la baja; los tres
  ganadores). Laboratorio (NAS100 M15 24 h, coste 0,8 pb, 12 versiones: caja de 1/2/4 velas,
  salida a 4 h/8 h, TP 2R o SL 0,2 %/TP 0,5 %): **ninguna gana en los tres tramos** (p. ej.
  caja 22:45, SL al otro lado, salida a 4 h: −0,05 / −0,04 / −0,19 R); tras la ruptura el
  recorrido a favor y en contra es el mismo (días con más a favor 39–51 %). Se le recomendó no
  operarla en real (spread nocturno más alto); el usuario la prueba en demo igualmente y
  apunta stop y salida fijados de antemano. Las velas de 22:30/22:45 tampoco muestran patrón
  de dirección (mismo color 46–51 %, siguen la dirección del día 48–51 %).
  - **Registro de la prueba 🌙:**

    | Fecha (noche) | Ruptura de la caja | Operación | Resultado |
    |---|---|---|---|
    | 2026-10-14 (caja de las 22:45 del 13) | Al alza (caja ~30.535–30.570) | Compra ~30.585 a la 01:15 → cierre ~30.652 a las 05:15 del 14 (horas de su gráfico) | ✅ **+27,40 €** (su historial: compra 0,5 en 30.588,6 → 30.650,0, cerrada a las 05:26; ~+61 puntos) |
    | 2026-10-15 (caja de las 22:45 del 14) | A la baja (caja ~29.925–29.980) | Venta ~29.875 en la vela de las 00:00 → cierre ~29.805 en la de las 00:30 (horas de su gráfico) | ✅ **+44,21 €** (su historial: venta **0,8** en 29.869,0 → 29.807,3, cerrada a las 01:31; ~+62 puntos); el precio siguió bajando hasta ~29.690 a las 02:30 |

    | 2026-10-16 (caja de las 22:45 del 15) | A la baja | **2 ventas de 0,3** en 29.897,5 / 29.898,0: una cerrada a las 03:27 en 29.762,0 (+36,26 €, ~+135 pts) y la otra a las 14:39 en 29.868,3 (+7,91 €) | ✅ **+44,17 €** |

    | 2026-10-19 (lunes; caja de las 22:45 anterior, tras el fin de semana) | Al alza | **2 compras de 0,2** en 29.333,4 / 29.329,9: cerradas a las 05:04 en 29.524,6 (+34,05 €, ~+191 pts) y a las 06:24 en 29.573,7 (+43,42 €, ~+244 pts) | ✅ **+77,47 €** |

    | 2026-10-20 (martes; caja de las 22:45 del 19) | A la baja | **2 ventas de 0,1** en 29.525,9 / 29.525,8 → 29.424,2 / 29.427,2, cerradas a las 08:58 (~+100 pts cada una) | ✅ **+17,84 €** (el balance subió 47,25 €: los +29,41 € restantes son una **venta de oro** de 0,07 cerrada el 19/10 a las 23:04, fuera de la prueba) |

    | 2026-10-21 (miércoles; caja de las 22:45 del 20) | Al alza | **2 compras de 0,1** en 29.787,9 / 29.788,7 → 29.566,2 / 29.567,9, cerradas a las 12:03 (**~−221 pts**, sin stop de 0,2 %: con él, ~−11 €) | ❌ **−39,46 €** (−19,77 y −19,69): primera noche perdedora |

    | 2026-10-22 (jueves; caja de las 22:45 del 21) | A la baja | **1 venta de 0,1** en 29.730,7 → 29.494,3, cerrada a las 05:53 (~+236 pts) | ✅ **+21,03 €** |

    | 2026-10-26 (lunes; caja de las 22:45 del viernes 23, abierta el fin de semana) | Al alza | **compras de 0,5 y 0,2** en 29.087,1 / 29.084,7 → 29.138,4 / 29.139,4, cerradas a la 01:00 del lunes | ✅ **+32,61 €** (ojo: el swap del fin de semana restó ~−14,5 €) |
    | 2026-10-27 (martes; caja de las 22:45 del 26) | A la baja | **2 ventas de 0,5** en 29.265,6 / 29.257,2 → 29.204,3 / 29.186,2, cerradas a las 08:28 / 08:30 | ✅ **+59,25 €** |

    | 2026-10-29 (jueves; caja de las 22:45 del 28) | A la baja | **6 ventas de 0,5** en 3 tandas (~+30 € cada una, ~68–70 pts): 29.674,9 / 29.676,5 → 29.606,6 cerradas a las 23:38 del 28; 29.575,6 / 29.572,8 → 29.506,7 / 29.503,9 cerradas a la 01:25; 29.519,8 / 29.512,6 → 29.451,8 / 29.443,6 cerradas a las 04:47 / 04:48 | ✅ **+185,22 €** (+30,62, +31,33, +30,90, +30,90, +30,51, +30,96). Ese día también una venta de oro de 0,5 (+96,50 €), fuera de la prueba |

    | 2026-10-30 (viernes; caja de las 22:45 del 29) | A la baja | **2 ventas de 0,5** en 29.317,1 / 29.318,4 → 29.245,7 cerradas a las 23:01 del 29 (+31,98 y +32,56 €) y **2 de 0,1** en 28.949,7 / 28.946,1 → 28.722,7 / 28.708,9 cerradas a las 04:06 / 04:21 (~+230 pts: +20,26 y +21,16 €) | ✅ **+105,96 €** |

    | 2026-11-03 (martes; caja de las 22:45 del 2) | Al alza | **2 compras de 1,4** en 28.058,1 / 28.093,5 → 28.106,1 / 28.138,1, cerradas a las 01:19 / 01:22 | ✅ **+115,89 €** (+60,08 y +55,81) |
    | 2026-11-04 (miércoles; caja de las 22:45 del 3) | Al alza | **2 compras de 1,7** en 28.296,7 / 28.293,1 → 28.319,0 / 28.318,7, cerradas a la 01:00 / 01:14 | ✅ **+72,78 €** (+33,88 y +38,90) |

    | 2026-11-11 (miércoles; caja de las 22:45 del 10) | Al alza | **3 compras de 0,5** en 27.983,7 / 27.975,7 / 27.974,7 → 28.003,7 / 28.002,5 / 28.000,0, cerradas a las 05:00 (~+20–27 pts) | ✅ **+32,29 €** (+8,96, +12,00 y +11,33; el swap de esa noche restó −10,08 €) |

    | 2026-11-13 (viernes; caja de las 22:45 del 12) | Al alza | **2 compras de 0,5** en 28.393,2 / 28.389,0 → 28.473,4 / 28.480,0, cerradas a la 01:41 / 01:42 (~+80–90 pts) | ✅ **+77,45 €** (+36,28 y +41,17) |

    Acumulado 🌙 hasta el 13/11: **+874,11 €** (14 de 15 noches ganadoras).

- **CERRADA (2026-12-02): Prueba 2.0 de la caja** — la cuenta de 200 € se quemó tras el 24/11; el usuario pidió no
  registrar más operaciones ("No registres nada déjalo ahí") y quitarla de los proyectos en curso. Se deja el registro como
  historial. (**Inicio oficial el 2026-11-22**, cuenta nueva de **200 € en IC Markets**, con los
  avisos del bot; antes, reiniciada el 18/11 en la cuenta demo anterior). Lo operado en la cuenta anterior (p. ej. la
  compra de 0,2 de la noche del 20/11) **no cuenta** — decisión del usuario. Las 2 ventas del 17/11 (+43,50 €, con las reglas anteriores) se quitaron del registro
  a petición del usuario ("quítala, que comenzamos desde cero").

  | Fecha | Caja | Operaciones | Resultado |
  |---|---|---|---|
  | 2026-11-23 | 📦 compra | **2 compras de 0,1** en 26.517,6 / 26.535,1 → 26.720,9 / 26.738,9, cerradas a las 17:00 (~+203 pts cada una) | ✅ **+37,25 €** (+18,60 y +18,65) |
  | 2026-11-24 | 🌙 compra (caja de las 22:45 del 23) | **1 compra de 0,3** en 26.877,8 → 26.950,0, cerrada a las 03:10 (~+72 pts). En el NQ la vela decisiva fue la de las 03:00 (verde por encima, 169 pts frente a una caja de 167) → aviso BUY a las 03:15; cerró antes del aviso | ✅ **+19,85 €** |

  | 2026-11-24 | 📦 compra | **1 compra de 0,3** en 26.408,8 → 25.988,6, cerrada a las 17:44 (**~−420 pts, sin stop**). Caja de 232 pts; la vela de las 16:30 (doji, 5 pts de cuerpo) no confirmó; la M5 de las 16:45 cerró solo 12 pts por encima → aviso BUY "16:50" que **llegó a las 16:55:56** (retraso de Yahoo): el precio ya había subido ~50 pts, desde su entrada el máximo fue ~+23 pts y luego cayó ~400. El bot avisó "TP +70" contando desde su precio de referencia (NQ 26.392 → máx. 26.501), no alcanzable para el usuario | ❌ **−115,00 €** |

  Acumulado 2.0: **−57,90 €** en 4 operaciones (3 ganadoras, 1 perdedora); cuenta 200 € → **142,10 €** (lote 0,3 hasta 600 €).

## Arquitectura

Un solo archivo: `senal_trading_xauusd.py` (bot de Discord con `discord.py`, bucle cada
`INTERVALO_REVISION_MINUTOS` = 5 min, servidor HTTP de salud en `PORT`).

Flujo de `revisar_senal()`: fin de semana / horario → velas M15 (Twelve Data, respaldo
Alpha Vantage; 500 velas con la FVG) → solo cerradas → `_seguir_senales_abiertas()`
(WIN/LOSS/TIMEOUT y aviso a Discord) → si hay vela nueva: con la FVG, `_revisar_fvg()`
(rejuega `fvg_simular()` sobre las 500 velas + diarias cacheadas 1 h y, si la última vela da
entrada y no hay otra FVG abierta, envía "🧪 FVG EXPERIMENTAL" + seguimiento + CSV); con la
clásica, tendencia combinada → patrones, banderas, barrido, estructura → score → enviar.
`fvg_simular()` da exactamente las mismas entradas que el laboratorio (verificado en
2019–2020 y 2026).

Nasdaq: bucle propio `revisar_nasdaq_periodicamente` (cada 5 min, lun–vie, 10:00–16:30 NY,
independiente del horario y de la pausa del oro). `revisar_nasdaq()` solo pide datos cuando
cerró una vela M15 (:00/:15/:30/:45) o terminó la sesión (~26 consultas al día: 1300 velas
de 5 min del QQQ en hora de Nueva York), rejuega el día con `ruido_simular_dia()` (decide a
las :00/:30) y con `r1_simular_dia()` (`_procesar_r1`, avisos en `avisados_r1`) y manda
los avisos que falten. Solo guarda qué avisos se mandaron (`nasdaq_estado.json`): tras un
reinicio sigue avisando de los stops y del cierre de una operación ya avisada, y no avisa
entradas de hace más de 20 min **ni las decididas más de 5 min antes de arrancar el proceso**
(`_entrada_antigua`): el disco de Northflank no guarda `nasdaq_estado.json` entre despliegues
y el 12/10 un redeploy repitió la VENTA de las 16:30 a las 16:47. Cada operación cerrada va a `historial_nasdaq.csv`
(resultado en %). `ruido_simular_dia()` da las mismas operaciones que el laboratorio
(1266 / 907 / 95 en 2010–15 / 2016–20 / 2026); `r1_simular_dia()` también (453 / 356 / 48,
+0,13 / +0,20 / +0,27 R). Cada operación R1 cerrada va a `historial_nasdaq_r1.csv` (en R).

Caja USTEC (`!caja_test`, sin avisos): `_velas_nq_yahoo()` (NQ=F, M15, 60 días, hora NY, solo velas
cerradas) → `caja_simular()` (cajas 📦 08:00 NY con la vela de las 09:30 NY y 🌙 15:45 NY
con la vela de las 18:45 NY (01:45 de su gráfico, desde el 18/11), `_caja_noche_vela`, misma ruptura `_caja_ruptura`: cierra fuera y mide el doble que la vela de la caja, o si no, dentro de la
vela siguiente la primera M5 que cierra fuera (`_caja_sale_m5`); salida con
`_caja_salida`: TP 70 pts, sin stop (desde el 28/12 ya no compara con el de 0,2 % ni el del otro lado de la caja); si una vela M15 toca stop y TP se mira dentro con velas M5 de Yahoo y, si no se sabe,
stop; cierre forzado a las 16:00 NY o a las 08:00 NY del día siguiente) → `generar_reporte_caja()` compara cada día con `operaciones_ustec.csv`
(misma dirección o no; la noche cuenta el día de trading siguiente a la caja) y lista también los
días que el usuario operó sin señal del bot. Primer `!caja_test` en vivo el 15/11: Yahoo responde desde
Northflank y la caja del 13/11 cuadra con su gráfico (42 pts frente a ~40; precios del NQ ~85 pts por encima).
Ese día la vela de las 16:45 subió ~88 pts por encima de la entrada antes de caer ~130: con el stop de 0,2 %
(~56 pts) el resultado depende del orden dentro de la vela; por eso se añadieron las M5 y los otros dos stops.

Avisos en vivo de las cajas: `revisar_caja_periodicamente` (cada minuto) → `revisar_caja_factores()` (17:15 de su gráfico, de 10:15 a 10:40 NY hasta que llega la vela de las 10:00 NY) y `revisar_caja_apertura()`
(pide velas al NQ de 09:45 a 10:05 NY y luego cada 5 min si hay operación) y `revisar_caja_noche()` (a las 16:00 NY
para la caja y a las 19:00 NY para la vela de la 01:45 de su gráfico, `_caja_noche_vela`, y cada 5 min con operación); comparten
`_caja_decidir` (1.ª vela con el doble o, si no, aviso de espera y entrada con la primera M5 de la 2.ª vela que sale de la caja; la 🌙 va aparte con `_caja_decidir_noche`: primera vela decisiva de la 01:45 a las 05:00, revisada justo tras cerrar cada M15), `_caja_aviso_entrada` y `_caja_seguir`; estado en memoria (`_caja_vivo`, `_caja_noche`) y, tras un reinicio, no manda avisos de velas cerradas hace más de 20 min
(`CAJA_MAX_RETRASO_MIN`). Si una vela toca stop y TP, mira sus velas M5.

API de la app (`iniciar_servidor_web`): `/api/caja/hoy` → `caja_api_hoy()` (lee `_caja_vivo` /
`_caja_noche`, que guardan además `caja`, `cabecera` y `resultado`) y `/api/avisos` →
`caja_api_avisos()` (`_caja_avisos_api`, lo rellena `_caja_avisar` con lock). Contrato:
`ustec-caja-ios/docs/API.md`.

Respaldo: `_restaurar_respaldo()` en `on_ready` (antes de los bucles) y `_subir_respaldo()` cada
5 min si cambió la firma (tamaño + fecha) de algún archivo de estado.

Archivos de estado (en el directorio de trabajo, o donde digan las variables; todos van al
respaldo de Discord):
- `historial_senales.csv` — una fila por señal con `resultado` PENDIENTE/WIN/LOSS/TIMEOUT.
- `senales_abiertas.json` — señales que aún no tocaron SL/TP (sobrevive a reinicios si
  el disco es persistente).
- `historial_nasdaq.csv` — una fila por operación del Nasdaq cerrada (entrada, salida, % y motivo).
- `nasdaq_estado.json` — avisos del Nasdaq ya mandados hoy (zona de ruido y R1).
- `historial_nasdaq_r1.csv` — una fila por operación R1 cerrada (TP/SL/CIERRE y resultado en R).
- `cajas_estado.json` — estado de las cajas 📦/🌙/2.º factor y últimos avisos de la app (memoria entre redeploys).
- `operaciones_ustec.csv` (en el repo, no en el disco) — operaciones manuales del usuario para `!USTEC`;
  lo mantiene Claude y el bot lo lee de GitHub (`URL_OPERACIONES_USTEC`).

## Configuración / variables de entorno

| Variable | Para qué | Obligatoria |
|---|---|---|
| `DISCORD_BOT_TOKEN` | Token del bot de Discord | Sí |
| `DISCORD_CHANNEL_ID` | Canal donde publica | Sí |
| `TWELVE_DATA_API_KEY` | Velas XAU/USD (clave propia de este bot) | Sí |
| `ALPHA_VANTAGE_API_KEY` | Respaldo de velas | No |
| `TWELVE_DATA_BACKUP_API_KEY` | Segunda clave de Twelve Data | No |
| `ARCHIVO_HISTORIAL` / `ARCHIVO_SENALES_ABIERTAS` | Rutas de los archivos de estado | No |
| `ARCHIVO_HISTORIAL_NASDAQ` / `ARCHIVO_ESTADO_NASDAQ` / `ARCHIVO_HISTORIAL_NASDAQ_R1` | Rutas de los archivos del Nasdaq | No |
| `DISCORD_CHANNEL_ID_RESPALDO` | Canal del mensaje de respaldo (por defecto, el de señales) | No |
| `PORT` | Puerto del health check (8080) y de la API de la app | No |
| `API_TOKEN` | Token de la API de la app de iPhone (`/api/...`); sin él la API está apagada | No |
| `CTRADER_CLIENT_ID` / `CTRADER_CLIENT_SECRET` / `CTRADER_ACCESS_TOKEN` | cTrader Open API: velas de USTEC en tiempo real para las cajas (sin ellas, Yahoo) | No |
| `CTRADER_REFRESH_TOKEN` | Guardado para renovar el token a mano (el bot no lo usa) | No |
| `CTRADER_CUENTA` / `CTRADER_SIMBOLO` | Cuenta (login) y símbolo de cTrader si no son los de por defecto (primera demo, USTEC) | No |

El bot necesita el intent **Message Content** (para `!stats`, `!USTEC`, `!caja_test` y `!ctrader_test`; los botones 📊, 📈 y 📦 funcionan sin él) y el
permiso **Fijar mensajes** (respaldo).

## Despliegue (Northflank)

- Rama desplegada: `main`. Build por `Dockerfile`.
- Plan gratuito: **sin CD**. Tras cada merge hay que ir a Northflank → *Builds* → último
  build → *Deploy* (lo hace el usuario; Claude no tiene acceso a Northflank).

## Historial de cambios

- 2026-12-31 — Cajas: Yahoo dejó de dar velas del NQ con `range=1d/5d` (el 31/12 no salió ningún aviso); si vienen vacías, `_velas_nq_yahoo` pide `1mo`.
- 2026-12-30 — Caja 📦: aviso de factores a las 17:15 (color de la 9.ª vela, 16:30 y mayor ruptura).
- 2026-12-28 — Botón 📦 Caja: operaciones, ganadoras, en pérdida, acierto y € de la regla de la caja.
- 2026-12-28 — `!caja_test` en un solo mensaje: resumen, semana a semana, cierres sin TP y tu comparación (sin las columnas de stop).
- 2026-12-13 — Seguridad: claves solo por variables de entorno, `.env.example`, `.gitignore`/`.dockerignore` y `__pycache__/` fuera del repo.
- 2026-12-06 — Avisos de las cajas cortos, con precio de referencia del NQ y "entra ya a mercado".
- 2026-12-06 — Cajas: memoria entre redeploys (`cajas_estado.json` en el respaldo de Discord).
- 2026-12-03 — cTrader apagado (`CTRADER_ACTIVO = False`): las cajas vuelven al NQ de Yahoo, sin aviso.
- 2026-12-03 — `!USTEC` sin la prueba 2.0 (solo el total de la prueba 1).
- 2026-12-03 — Cajas con velas de USTEC en tiempo real desde cTrader (Yahoo de respaldo) y `!ctrader_test`.
- 2026-12-03 — Caja 🌙: el 2.º factor también avisa con la ruptura de estructura (último máximo/mínimo).
- 2026-12-02 — Aviso de entrada de las cajas sin la línea de la cuenta (`CAJA_MOSTRAR_CUENTA = False`).
- 2026-12-02 — Prueba 2.0 cerrada (cuenta quemada; sin más registros). Oro, ATLAS y niveles del día siguen en pausa.
- 2026-11-25 — Caja 🌙: 2.º factor de la 8.ª vela (aviso aparte; la regla no cambia).
- 2026-09-26 — PR #1: auditoría (velas cerradas, rupturas por cruce, claves por timestamp,
  `_sin_secretos`, escritura atómica, caché de velas con lock, horario de mercado USA,
  envío a Discord con control de errores).
- 2026-09-30 — PR #2: score mínimo 70; las señales por debajo ya no se envían.
- 2026-10-04 — PR #3: solo PREMIUM (score ≥ 80).
- 2026-10-05 — PR #4: filtro de tendencia EMA20 diaria + dirección del día (deben coincidir).
- 2026-10-05 — PR #5: aviso en Discord cuando una señal toca TP, SL o expira.
- 2026-10-05 — Creado este `CLAUDE.md`.
- 2026-10-06 — Estrategia FVG experimental (ESTRATEGIA_SENALES = "fvg"), `!stats` como el de
  ATLAS y `PYTHONUNBUFFERED=1` en el Dockerfile.
- 2026-10-07 — FVG experimental: máximo 1 señal al día.
- 2026-10-08 — Nasdaq (USTEC) "zona de ruido" en prueba, con datos del QQQ, avisos propios
  (📈) y apartado en `!stats`.
- 2026-10-09 — Nasdaq R1 (solo compras) en prueba: avisos 📊, historial en R y apartado en
  `!stats`; el QQQ se pide en cada vela M15 (~26 consultas al día).
- 2026-10-12 — "ORO -- estado" cada hora (antes cada 10 min), solo en horario operativo y con
  el precio redondeado. Confirmado en vivo: Twelve Data da el QQQ con la clave gratis (primer
  aviso 📈 VENTA a las 16:30 Madrid).
- 2026-10-12 — Nasdaq: avisos con USTEC ≈ y puntos; sin avisos repetidos tras un redeploy.
- 2026-10-16 — Botón 📊 Estadísticas y respaldo de los historiales en un mensaje fijado de Discord.
- 2026-10-21 — Comando `!USTEC` y botón 📈 con las operaciones manuales del Nasdaq (`operaciones_ustec.csv`).
- 2026-10-29 — Nasdaq del bot (zona de ruido y R1) desactivado; Señales solo con el oro.
- 2026-10-29 — FVG: tope de 5 señales al día (antes 1).
- 2026-11-24 — Prueba 2.0: tarde del 24/11 (📦 compra 0,3 con aviso tardío, −115 €; cuenta 142,10 €).
- 2026-11-24 — Prueba 2.0: noche del 24/11 (🌙 compra 0,3, +19,85 €; cuenta 257,10 €).
- 2026-11-23 — Prueba 2.0: primeras operaciones (23/11, 📦 2 compras, +37,25 €; cuenta 237,25 €).
- 2026-11-23 — Prueba 2.0: inicio oficial el 22/11 en IC Markets con 200 € (lo de la cuenta anterior no cuenta).
- 2026-11-23 — API de solo lectura para la app de iPhone (`/api/caja/hoy`, `/api/avisos`, con `API_TOKEN`).
- 2026-11-20 — Oro en pausa (`ORO_ACTIVO = False`): el bot solo avisa de la caja de USTEC.
- 2026-11-20 — Caja 🌙: primera vela decisiva de la 01:45 a las 05:00 (fuera de la caja por el lado de su color y ≥ la vela de la caja).
- 2026-11-19 — Caja 📦: la vela M5 de la 2.ª oportunidad tiene que cerrar ≥ 5 pts fuera de la caja (`CAJA_MARGEN_M5`).
- 2026-11-18 — Caja 🌙: si la vela de la 01:45 no confirma, entrada en el sentido de la vela de las 02:00 (aviso 02:15).
- 2026-11-18 — Caja 🌙: confirma la vela de la 01:45 de su gráfico (8.ª tras la caja; aviso 02:00–02:05) y, si no, dentro de la de las 02:00.
- 2026-11-18 — Prueba 2.0: lote 0,3 hasta que la cuenta llegue a 600 € y luego 0,5 (`_caja_lote`, en el aviso).
- 2026-11-18 — Prueba 2.0 reiniciada desde cero (quitadas las operaciones del 17/11).
- 2026-11-17 — Prueba 2.0 de la caja: columna `prueba` en `operaciones_ustec.csv` y `!USTEC` con la 2.0 aparte.
- 2026-11-17 — Cajas sin stop: salida en el TP de 70 pts o en el cierre forzado.
- 2026-11-17 — Cajas: si la 1.ª vela (16:30 / 01:00) no confirma con el doble, se entra dentro de la siguiente (16:45 / 01:15) en cuanto una vela M5 sale de la caja.
- 2026-11-16 — Caja 🌙: un solo aviso a la 01:15 con la vela de la 01:00 (reapertura).
- 2026-11-16 — Aviso "📏 caja marcada" al empezar a vigilar cada caja.
- 2026-11-15 — Avisos en vivo de la caja 🌙 (22:45 → ruptura hasta las 05:00; la del viernes, en la reapertura del domingo).
- 2026-11-15 — Avisos en vivo de la caja 📦 de USTEC (un aviso a las 16:45: confirmación y doble de la vela de las 16:30, BUY/SELL, TP 70 pts).
- 2026-11-15 — Comando `!caja_test`: la regla de la caja de USTEC simulada con el futuro NQ (Yahoo) y comparada con las operaciones del usuario.
- 2026-10-11 — Laboratorio del patrón del usuario (vela de las 15:00 / confirmación a las
  16:30): queda como prueba manual del usuario (ver "Pendiente"); sin cambios en el código.
