# Recepción IA

**Recepcionista telefónica con IA para clínicas y pequeños negocios. Contesta las llamadas que hoy se pierden, capta el motivo y los datos, deriva a una persona cuando hace falta y deja cada llamada registrada. La demo funciona en este ordenador, sin cuentas de pago ni configurar nada.**

[![CI](https://github.com/Ces107/recepcion-ia/actions/workflows/ci.yml/badge.svg)](https://github.com/Ces107/recepcion-ia/actions/workflows/ci.yml)

---

## El problema, en una frase

Una clínica dental, un fisio o un veterinario de barrio pierde llamadas todos los días: el dueño está con un paciente y no puede coger el teléfono. Entre el 62% y el 85% de quien llama y no le cogen **no vuelve a llamar**: se va al de al lado. Cada una de esas llamadas era una cita.

Recepción IA contesta esas llamadas, se entera de qué necesita la persona, apunta su nombre y su teléfono, y avisa al negocio por WhatsApp. Si la cosa es urgente o el que llama quiere una persona, deriva sin atraparlo en un robot.

## La demo en 30 segundos

```bash
pip install -e ".[dev]"
recepcion-ia                       # abre http://localhost:8000
```

En la pantalla:

1. Escribe el nombre del negocio (por ejemplo, el de la clínica que tienes delante) y elige el tipo.
2. Pulsa **Simular llamada entrante**. El asistente saluda con el aviso legal y pregunta.
3. Responde como respondería un cliente (puedes hablar con el micrófono o usar los botones).
4. Al colgar, la llamada aparece en el panel **Llamadas salvadas**, con el aviso exacto que recibiría el negocio por WhatsApp.

Eso es lo que se enseña en mostrador: la herramienta capta una llamada de verdad, delante del dueño, con el nombre de su propio negocio.

## Qué hace

- **Capta lo que importa y nada más**: nombre, teléfono y motivo. Minimización de datos por defecto (RGPD).
- **Aviso en el segundo 0**: avisa de que es un sistema automático y de que se toma nota para devolver la llamada.
- **Deriva a una persona** cuando detecta una urgencia del sector (por ejemplo «mi perro no respira», «mucho dolor», «sangra») o cuando el que llama pide hablar con alguien. Nunca deja a nadie atrapado.
- **Panel de llamadas salvadas**: cada llamada captada queda registrada. Es el informe que justifica el servicio mes a mes.
- **Aviso por WhatsApp** listo para enviar al dueño, con prioridad normal o urgente.
- **Cuatro sectores incluidos**: clínica dental, fisioterapia, veterinario y peluquería. Añadir uno nuevo es añadir una entrada de configuración.

## Modo demostración y modo real

| | Modo *scripted* (por defecto) | Modo *live* |
|---|---|---|
| Cerebro | Guion determinista | API de Anthropic (Claude) |
| Requiere | Nada | `ANTHROPIC_API_KEY` + `pip install -e ".[live]"` |
| Para qué | Enseñar la demo sin coste ni internet | Respuestas más naturales en el piloto |

El flujo crítico (aviso legal, captura de datos, derivación) es **siempre** determinista. El modo *live* solo reescribe el tono del texto para que suene más natural; si la API falla, cae al texto base. Así el cumplimiento nunca depende del modelo.

## De la demo a la línea real

La demo simula la llamada en pantalla. Para conectar el mismo asistente a un número de teléfono real (que suene cuando el negocio no coge), el camino está documentado en [`docs/produccion-twilio-retell.md`](docs/produccion-twilio-retell.md): Twilio para el número español, Retell o Vapi para la voz, y el mismo motor de este repositorio para la lógica. Eso se monta una vez vendido el piloto, no antes.

## Cómo se vende esto

Este repositorio incluye el material de venta pensado para negocios locales (la zona de referencia es el Camp de Morvedre / Sagunto, pero sirve para cualquier sitio):

- [`ventas/one-pager.md`](ventas/one-pager.md) — la hoja de una página.
- [`ventas/guion-puerta.md`](ventas/guion-puerta.md) — qué decir al entrar por la puerta.
- [`ventas/pricing-y-rgpd.md`](ventas/pricing-y-rgpd.md) — precios y mínimos legales.
- [`ventas/objetivos-sagunto.md`](ventas/objetivos-sagunto.md) — a quién y por dónde.
- [`ventas/plan-canal.md`](ventas/plan-canal.md) — canales que funcionan y los que no (Wallapop no; Milanuncios sí, con matices).

## Estructura

```
src/recepcion_ia/
  agent.py      máquina conversacional (captura, urgencia, derivación)
  config.py     verticales de negocio (dental, fisio, veterinario, peluquería)
  rgpd.py       aviso del segundo 0 y mínimos de privacidad
  notify.py     generación del aviso de WhatsApp
  storage.py    registro de llamadas salvadas (JSON)
  llm.py        modo "live" opcional (Anthropic)
  server.py     API FastAPI + servidor de la demo
web/            la pantalla "tablet" (HTML/CSS/JS, sin build)
ventas/         material de venta
docs/           camino a producción
tests/          21 tests (motor, config, almacén, servidor)
```

## Calidad

```bash
python -m pytest      # 21 tests
python -m ruff check src tests
python -m mypy        # --strict
```

## Licencia

MIT. Ver [`LICENSE`](LICENSE).

> Aviso: el material de `ventas/` y `rgpd.py` cubre el mínimo defendible para una demo y un piloto. No es asesoría legal; el texto definitivo de privacidad lo valida cada negocio con su asesor.
