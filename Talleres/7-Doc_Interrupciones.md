### Concepto

Una interrupción es un requerimiento de prioridad que se le hace al microcontrolador. En ese punto, el microcontrolador deja de hacer su tarea, va y atiende la interrupción y finalmente retorna donde estaba para continuar con su tarea.

Las interrupciones son eventos que detienen temporalmente la ejecución del programa principal para ejecutar una tarea de interrupción de forma inmediata. Después de completar la tarea, el microcontrolador reanuda la ejecución del programa principal desde donde se había detenido, sin perder el contexto.

### Funcionamiento
- Detección: El microcontrolador detecta un evento (por ejemplo, la presión de un botón, un timer que expira o un dato recibido por serial) que está configurado para generar una interrupción.
- Suspensión: El procesador deja de ejecutar las instrucciones del programa principal en ese momento.
- Salto a la Rutina: El microcontrolador guarda el estado actual y salta a una rutina de servicio de interrupción (ISR), que es una pequeña función de código para manejar ese evento específico.
- Ejecución de la ISR: La ISR se ejecuta y realiza la tarea que necesita, como cambiar el estado de un LED o leer un dato.
- Retorno: Una vez que la ISR termina, el microcontrolador restaura el estado anterior y vuelve a la ejecución del programa principal justo en el punto donde fue interrumpido.
---

### ⚠️ Pines con restricciones o que **debes evitar**

| GPIO      | Estado           | Razón / uso especial                                                                                                                                            |
| --------- | ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **6–11**  | 🚫 No usar        | Conectados al flash SPI (interno).                                                                                                                              |
| **34–39** | ⚠️ Solo entrada   | Puedes usarlos con interrupciones, **pero no puedes escribir ni activar resistencias internas (pull-up/down)**. Necesitan resistencias externas si es un botón. |
| **0**     | ⚠️ Boot mode      | Solo usar si sabes lo que haces; puede alterar el arranque.                                                                                                     |
| **2**     | ⚠️ LED o boot     | Debe mantenerse bajo al arrancar.                                                                                                                               |
| **12**    | ⚠️ Boot strapping | Si está alto al arranque, el ESP no inicia.                                                                                                                     |
| **15**    | ⚠️ Boot strapping | Igual: debe estar en bajo para arrancar.                                                                                                                        |

---

### 💡 Pines seguros para interrupciones de sensores/botones

```
GPIO 4, 5, 13, 14, 16, 17, 18, 19, 21, 22, 23, 25, 26, 27, 32, 33
```

```python
from machine import Pin

def callback(p):
    print("Interrupción en pin", p)

boton = Pin(27, Pin.IN, Pin.PULL_UP)
boton.irq(trigger=Pin.IRQ_FALLING, handler=callback)
```

---

### 🔍 Resumen

| Tipo de pin   | Ejemplos                  | ¿Interrupciones? | Notas                               |
| ------------- | ------------------------- | ---------------- | ----------------------------------- |
| GPIO estándar | 4–19, 21–23, 25–27, 32–33 | ✅                | Totalmente seguros                  |
| Solo entrada  | 34–39                     | ✅                | Solo entrada, sin pull-ups internos |
| Boot críticos | 0, 2, 12, 15              | ⚠️                | Usar con precaución                 |
| Flash SPI     | 6–11                      | 🚫                | No usar nunca                       |
