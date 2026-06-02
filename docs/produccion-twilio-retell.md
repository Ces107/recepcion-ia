# De la demo a la línea telefónica real

La demo de este repositorio simula la llamada en pantalla. Para que el asistente conteste un teléfono de verdad cuando el negocio no coge, hace falta conectar tres piezas. Esto se monta **una vez vendido el piloto**, no antes (evita pagar números y minutos sin cliente).

## Las tres piezas

1. **Número y enrutado de llamada: Twilio.**
   - Un número español (o portar/desviar el del negocio con «desvío si no contesta» o «si comunica»).
   - Cuando entra la llamada, Twilio la enruta al agente de voz.
   - Coste de referencia: número desde ~1 €/mes + minutos.

2. **Voz (hablar y entender): Retell AI o Vapi.**
   - Convierten voz a texto y texto a voz en castellano, con baja latencia.
   - Voz natural en español (por ejemplo, con ElevenLabs por debajo).
   - Coste de referencia: ~0,07 €/minuto. Con un mensual de 150 €, el margen es alto.

3. **El cerebro: el motor de este repositorio.**
   - La lógica de `agent.py` (captura, urgencia, derivación, RGPD) se expone como un endpoint que Retell/Vapi llaman en cada turno.
   - En producción conviene activar el modo *live* (`ANTHROPIC_API_KEY`) para respuestas más naturales, manteniendo el flujo determinista de captura.

## Flujo en producción

```
Llamada al negocio
      │  (no contestan en 4 tonos → desvío)
      ▼
   Twilio  ──►  Retell/Vapi (voz es-ES)  ──►  endpoint del motor (este repo)
                                                   │
                          ┌────────────────────────┤
                          ▼                         ▼
                 Aviso WhatsApp al dueño     Registro "llamada salvada"
```

## Recomendaciones del primer piloto

- **Empezar sin sincronización de agenda.** Captar el aviso y reenviarlo por WhatsApp, sin reservar directamente en el sistema del cliente (Koibox, Doctoralia, etc.). Esto elimina el 80% del riesgo de integración y la responsabilidad por una cita mal puesta. La reserva en vivo se añade solo después de tener una referencia pagada y una receta probada por plataforma.
- **Derivación siempre disponible.** El «le paso con una persona» tiene que funcionar de verdad: desvío al móvil del dueño o a recepción.
- **Grabación y aviso.** Si se graban llamadas, hay que avisarlo y cumplir RGPD. En el piloto, mejor no grabar audio: basta con guardar el aviso de texto.
- **WhatsApp.** Para enviar el aviso de forma fiable, WhatsApp Business API (vía un proveedor como 360dialog o Twilio). En el piloto puede valer un envío manual o un grupo, hasta validar.

## Qué NO montar todavía

- Sincronización bidireccional con agendas: caro y frágil, solo tras validar.
- Multivoz/multilingüe: castellano es suficiente para empezar en la zona.
- Panel de cliente sofisticado: el informe mensual de «llamadas salvadas» de este repo ya cumple.
