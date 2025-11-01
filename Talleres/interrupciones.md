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

### 💡 Pines ideales para interrupciones de sensores/botones

Los más seguros y prácticos:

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
