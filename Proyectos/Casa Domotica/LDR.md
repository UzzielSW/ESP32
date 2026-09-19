### 1. Componentes Necesarios (Lista de Materiales)

Para conectar un **LDR (Light Dependent Resistor)**, no basta con conectar el sensor directamente al ESP32. Necesitas crear un circuito específico.

**Los imprescindibles:**
1.  **ESP32:** Tu microcontrolador.
2.  **LDR (Fotoresistencia):** El sensor. Su resistencia cambia según la luz (mucha luz = baja resistencia; oscuridad = alta resistencia).
3.  **Resistencia Fija (10kΩ es lo ideal):** **¡Esto es imprescindible!** El ESP32 mide voltaje, no resistencia. Necesitas esta resistencia para crear un **Divisor de Voltaje**. Sin ella, el ESP32 no podrá leer los cambios del LDR.
4.  **LED:** El actuador que encenderemos.
5.  **Resistencia para el LED (220Ω o 330Ω):** **Imprescindible** para no quemar el LED ni el puerto del ESP32.

**Opcionales (pero recomendados):**
*   Protoboard (breadboard).
*   Cables jumper (macho-macho o macho-hembra).

---

### 2. El Concepto: Divisor de Voltaje
El pin analógico del ESP32 solo lee voltaje (de 0V a 3.3V).
*   Si conectas el LDR directo a 3.3V y al Pin, siempre leerás 3.3V.
*   Al poner el LDR en serie con una resistencia fija de 10kΩ, el voltaje en el punto medio cambiará cuando la resistencia del LDR cambie con la luz.

---

### 3. Diagrama de Conexiones

Vamos a usar el **GPIO 34** para leer el LDR (es un pin solo de entrada, ideal para ADC) y el **GPIO 2** para el LED (suele ser el LED integrado en la placa, pero puedes poner uno externo).

#### A. Circuito del LDR (Configuración Pull-Down)
En esta configuración: **Más Luz = Mayor Voltaje = Mayor valor en código.**

1.  Una pata del **LDR** va a **3.3V**.
2.  La otra pata del **LDR** va al **GPIO 34** (Pin de señal).
3.  En esa misma línea del **GPIO 34**, conecta una pata de la **Resistencia de 10kΩ**.
4.  La otra pata de la **Resistencia de 10kΩ** va a **GND**.

#### B. Circuito del LED
1.  **GPIO 2** -> Pata larga del LED (Ánodo).
2.  Pata corta del LED (Cátodo) -> Resistencia de 220Ω -> **GND**.

---

### 4. Programación en MicroPython

El ESP32 tiene un ADC (Convertidor Analógico-Digital) de 12 bits, lo que significa que nos dará valores entre **0 (0V)** y **4095 (3.3V)**.

Copia y pega este código en tu IDE (Thonny, uPyCraft, etc.):

```python
from machine import Pin, ADC
import time

# --- CONFIGURACIÓN ---

# 1. Configurar el sensor LDR (Entrada Analógica)
sensor_ldr = ADC(Pin(34))

# IMPORTANTE: El ESP32 por defecto lee hasta ~1V.
# Debemos atenuar la entrada para leer el rango completo de 0 a 3.3V.
sensor_ldr.atten(ADC.ATTN_11DB)

# 2. Configurar el LED (Salida Digital)
led = Pin(2, Pin.OUT)

# --- CALIBRACIÓN ---
# Define aquí a partir de qué valor consideras que "está oscuro".
# El valor va de 0 a 4095.
# Sugerencia: Ejecuta el script, tapa el sensor y mira qué valores imprime.
UMBRAL_OSCURIDAD = 1500

print("Iniciando lectura del LDR...")

while True:
    # Leer el valor analógico (0 - 4095)
    lectura = sensor_ldr.read()

    # Imprimir para depurar (ver qué valores da con luz y sin luz)
    print("Valor LDR:", lectura)

    # --- LÓGICA DE CONTROL ---

    # En nuestra conexión (LDR a 3.3V y Resistencia a GND):
    # Mucha luz = Valor alto
    # Poca luz = Valor bajo

    if lectura < UMBRAL_OSCURIDAD:
        print("Detectado: OSCURIDAD -> Encendiendo LED")
        led.value(1) # Encender
    else:
        print("Detectado: LUZ -> Apagando LED")
        led.value(0) # Apagar

    # Pequeña pausa para no saturar la consola
    time.sleep(0.5)
```

### 5. Explicación Experta y Ajustes Finos

1.  **`ADC.ATTN_11DB`:** Esta línea es crítica. El ADC del ESP32 es un poco particular. Sin esta atenuación, cualquier voltaje superior a 1.1V daría el valor máximo (4095). Con `11DB`, expandimos el rango para leer hasta los 3.3V (o cerca de 3.6V).
2.  **Calibración (El Umbral):**
    *   No hay un número mágico para `UMBRAL_OSCURIDAD`. Depende de la luz de tu habitación y de tu LDR específico.
    *   **Cómo calibrar:**
        1.  Corre el código.
        2.  Mira la consola: Con luz ambiente, quizás marque 2500 o 3000.
        3.  Pon el dedo sobre el LDR (simula oscuridad): Quizás baje a 500 o 1000.
        4.  Elige un número intermedio (ej. 1500) para tu variable `UMBRAL_OSCURIDAD`.
