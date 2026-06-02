# Ejemplos de conversación

Transcripciones reales de la demo (modo scripted, sin API). Útiles para ensayar el guion de puerta.

## 1. Cita normal (clínica dental)

```
IA: Le atiende un asistente automático. Tomaré nota de su consulta y sus datos de
    contacto para que le devuelvan la llamada. Si lo prefiere, dígame «quiero hablar
    con una persona» en cualquier momento. Hola, soy la asistente virtual de la
    Clínica Dental Sonríe. ¿En qué puedo ayudarle? ¿Pedir cita, una revisión o tiene
    alguna molestia?
Quien llama: Quería pedir cita para una limpieza
IA: Muy bien. ¿Me dice su nombre, por favor?
Quien llama: Me llamo María López
IA: Gracias, María López. ¿A qué teléfono le pueden devolver la llamada?
Quien llama: 600 123 123
IA: Perfecto. Confirmo: María López, teléfono 600123123, motivo «Quería pedir cita
    para una limpieza». ¿Es correcto?
Quien llama: Sí
IA: Estupendo. Le devolverán la llamada lo antes posible al 600123123. Que tenga un
    buen día.
```

Resultado: llamada salvada, prioridad normal, acción «Devolver la llamada».

## 2. Urgencia (veterinario)

```
IA: ... ¿En qué puedo ayudarle? ¿Quiere pedir cita o consultar por su mascota?
Quien llama: Mi perro no respira bien, es urgente
IA: Esto puede ser una urgencia veterinaria. Le paso ahora mismo con una persona y
    tomo sus datos por si se corta la llamada. ¿Me deja un teléfono por si se corta
    la llamada?
Quien llama: 666 555 444
IA: ... Ya he avisado para que le atiendan enseguida. Gracias.
```

Resultado: llamada salvada, prioridad URGENTE, acción «Derivado a persona».

## 3. El que llama quiere una persona (peluquería)

```
IA: ... ¿En qué puedo ayudarle? ¿Quiere pedir cita o información de un servicio?
Quien llama: Prefiero hablar con una persona
IA: Le paso con una persona de la peluquería para ayudarle mejor. ¿Me deja un
    teléfono por si se corta la llamada?
Quien llama: 611 222 333
IA: Le paso con una persona y dejo aviso con sus datos. Gracias.
```

Resultado: llamada salvada, prioridad normal, acción «Derivado a persona».
