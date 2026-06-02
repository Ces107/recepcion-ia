# Tech-debt (sweep inicial 2026-06-02)

Revisión adversarial del propio código tras la primera versión. Severidad
CRITICAL / HIGH / MEDIUM / LOW. Ninguno bloquea la demo ni el piloto; se listan
para no esconderlos.

- **TD-001 MEDIUM — negación de urgencia mal interpretada. [RESUELTO 2026-06-02]**
  `agent._detects_urgency` buscaba palabras clave por subcadena, así que «no es
  urgente, solo quería preguntar» disparaba la derivación por urgencia. Resuelto:
  ante una negación explícita de urgencia se exige una señal clínica fuerte
  (sangra, no respira, mucho dolor) para derivar; un «no es urgente» suelto sigue
  el flujo normal. Cubierto por `test_negated_urgency_does_not_handoff` y
  `test_negated_urgency_with_hard_signal_still_handoffs`.

- **TD-002 MEDIUM — sesiones en memoria sin expiración.**
  `server.create_app` guarda las sesiones en un dict que solo se limpia al
  terminar la llamada. Las sesiones abandonadas (sin `finished`) se acumulan.
  Para la demo/piloto da igual; en un despliegue largo es una fuga. Fix: TTL o
  tope de sesiones (p. ej. expirar a los 30 min).

- **TD-003 LOW — extracción de nombre heurística.**
  `extract_name` acierta en «me llamo X» y nombres cortos, pero puede recortar
  mal frases largas. La fase de confirmación lo mitiga (el llamante corrige).
  Fix real: pasar la extracción al modo live (LLM) cuando esté activo.

- **TD-004 LOW — CallStore reescribe el JSON entero por llamada.**
  `storage.CallStore._persist` es O(n) por registro. Correcto para demo/piloto
  (decenas de llamadas), no para miles. Documentado como simple a propósito.

- **TD-005 LOW — el modo live (llm.py) no tiene test.**
  Requiere `ANTHROPIC_API_KEY`. El camino de fallback (sin clave → scripted) sí
  está cubierto. Fix: test con un cliente Anthropic simulado.

- **TD-006 LOW — sin autenticación ni rate-limit en la API.**
  La demo es local. Si se expone públicamente, cualquiera puede crear sesiones.
  Antes de un despliegue abierto: añadir una clave o limitar por IP.
