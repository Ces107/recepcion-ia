# Precios y mínimos legales

## Precios

| Concepto | Precio | Cuándo se cobra |
|---|---|---|
| Puesta en marcha (setup) | desde 500 € (clínicas hasta 800 €) | Al arrancar el piloto, por Bizum o transferencia |
| Mantenimiento mensual | desde 150 €/mes (clínicas), desde 80 €/mes (resto) | Mensual, sin permanencia, cancelable |
| Hosting/número | incluido el primer mes del piloto | Después, dentro del mensual |

Reglas que funcionan en negocios locales (vienen del análisis de mercado, no son opinión):

- **El setup es el producto y el héroe de la venta.** Es un pago, es suyo, lo entienden. Cobrarlo el primer día filtra a los curiosos y financia el montaje (el coste real de la voz por minuto es de unos 0,07 €, así que el margen es alto).
- **El mensual nunca se vende como lo importante.** Se enmarca como mantenimiento cancelable. El dueño local desconfía del «todos los meses» porque ya le clavaron un SEO que no servía. No repitas ese trauma.
- **Una cita rescatada paga el mes.** En dental, una sola llamada de un implante o una urgencia recuperada cubre de sobra la cuota. Esa es la cuenta que cierra.

## Cobro

- Bizum o transferencia para el setup. Es inmediato y sin fricción.
- Para el recurrente, cuando haya volumen, una pasarela (Stripe) con recibo. Mientras tanto, transferencia mensual.
- Factura: alta de autónomo cuando empiece a haber ingresos recurrentes. Hasta el primer cobro real, no hace falta.

## Mínimos legales (RGPD) para el piloto

Esto cubre lo básico y defendible. El texto definitivo lo valida cada negocio con su asesor; no es asesoría legal.

1. **Aviso en el segundo 0.** El asistente avisa de que es automático y de que toma nota para devolver la llamada. Ya está en el código (`rgpd.py`). Base jurídica: medidas precontractuales a petición del interesado (art. 6.1.b RGPD).
2. **Datos mínimos.** Solo nombre, teléfono y motivo. Nada de datos de salud detallados: el motivo se guarda como lo dice la persona, sin pedir diagnósticos.
3. **Conservación limitada.** Los avisos se borran a los 30 días salvo que se formalice una cita.
4. **Encargado del tratamiento.** Tú tratas datos por cuenta del negocio: hace falta un contrato de encargado de tratamiento (plantilla sencilla) firmado con cada cliente antes del piloto.
5. **Transparencia.** El negocio añade una línea en su aviso de privacidad indicando que usa un asistente telefónico automático.

Para clínicas (datos de salud) conviene revisar el caso con el asesor del negocio antes de pasar de piloto a producción. En el piloto, captar solo nombre/teléfono/motivo mantiene el riesgo bajo.
