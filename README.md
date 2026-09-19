# Proyectos MicroPython para ESP32

Este repositorio contiene una colección de programas desarrollados en MicroPython para la placa ESP32. Incluye ejemplos básicos, proyectos avanzados con sensores, control de motores, integración IoT con Blynk y utilidades para el desarrollo con microcontroladores ESP32.

## ¿Por qué MicroPython?

### Desarrollo Rápido

Si el beneficio clave es **rapidez y productividad**, MicroPython es superior.

### Rendimiento y Tiempo Real
**Mejor opción:** ESP-IDF
- Código nativo
- Control total de tareas FreeRTOS
- Interrupciones precisas
- Menor latencia

**Conclusión:** Si necesitas **tiempos determinísticos o alto rendimiento**, Python no es la mejor opción.

### Mantenibilidad del Código
**Mejor opción:** MicroPython


### Uso de Memoria y Energía
**Mejor opción:** ESP-IDF
- Menor footprint
- Mejor control de modos sleep
- Menor consumo energético

MicroPython consume más RAM y flash.

### Acceso a Hardware Avanzado
**Mejor opción:** ESP-IDF
- Drivers oficiales completos
- Acceso a registros
- Configuración profunda de periféricos

### Conectividad e IoT
**Mejor opción:** MicroPython
- WiFi, MQTT, HTTP con pocas líneas
- Ideal para APIs, servidores, cloud
- Desarrollo rápido de sistemas IoT funcionales

### Tabla Resumen Ejecutiva

| Beneficio prioritario  | Mejor elección |
| ---------------------- | -------------- |
| Desarrollo rápido      | MicroPython    |
| Alto rendimiento       | ESP-IDF        |
| Prototipado            | MicroPython    |
| Producción industrial  | ESP-IDF        |
| IoT / redes            | MicroPython    |
| Bajo consumo extremo   | ESP-IDF        |
| Código simple y limpio | MicroPython    |
| Control total          | ESP-IDF        |

#### Práctica en la Industria

* **Prototipo → MicroPython**
* **Validación funcional → MicroPython**
* **Producto final crítico → C/C++ (ESP-IDF)**
* **Producto IoT no crítico → MicroPython incluso en producción**

Cada vez más startups **mantienen MicroPython en producción** cuando el hardware lo permite.

## Estructura del Proyecto

### Archivos Principales

- `main.py`: Programa principal que implementa un sistema IoT completo con Blynk. Incluye conexión WiFi, comunicación MQTT y control de dispositivos.

- `config.py`: Archivo de configuración que contiene las credenciales de WiFi y Blynk para la conexión IoT.

- `demo.py`: Módulo que implementa la lógica del dispositivo IoT, incluyendo control de LEDs y comunicación con la plataforma Blynk.

### Integración IoT con Blynk

El proyecto incluye una implementación completa de IoT utilizando la plataforma Blynk:

- **Conexión MQTT**: Comunicación segura con Blynk.Cloud usando SSL/TLS
- **Control remoto**: Control de LEDs desde la aplicación móvil Blynk
- **Terminal virtual**: Comunicación bidireccional con comandos de texto
- **Monitoreo en tiempo real**: Visualización del estado de los dispositivos

**Configuración requerida:**
- Cuenta en Blynk.Cloud
- Template ID: `TMPL2xWZjZgMt` (MQTT Demo)
- Token de autenticación del dispositivo
- Certificado SSL para conexión segura

### Proyectos de Sensores

#### Sensor DHT11 (Talleres/DHT.py)
Monitor avanzado de temperatura y humedad con estadísticas completas:
- **Funcionalidades:**
  - Lectura continua de temperatura y humedad
  - Cálculo de estadísticas (mínimo, máximo, promedio)
  - Cálculo del punto de rocío
  - Índice de confort térmico
  - Sistema de alertas por humedad alta/baja
  - Manejo de errores y reintentos
- **Conexiones:**
  - Sensor DHT11: GPIO23
  - Alimentación: 3.3V o 5V
  - GND: Tierra común

#### Sensor LM35 (Talleres/LM35.py)
Sistema completo de monitoreo de temperatura con calibración:
- **Funcionalidades:**
  - Lectura de temperatura con promediado de muestras
  - Sistema de calibración automática
  - Registro de datos en formato JSON
  - Menú interactivo con múltiples opciones
  - Conversión a grados Celsius y Fahrenheit
- **Conexiones:**
  - Sensor LM35: GPIO34 (ADC1_CHANNEL_6)
  - Alimentación: 5V
  - GND: Tierra común
  - Capacitor de desacoplamiento: 0.1µF (recomendado)

#### Sensor de Temperatura Interna (Talleres/T4.py)
Monitoreo de la temperatura interna del ESP32:
- **Funcionalidades:**
  - Lectura de temperatura del núcleo del procesador
  - Monitoreo de carga de trabajo del chip
  - Detección de sobrecalentamiento
  - Lectura de voltaje en pin ADC
- **Conexiones:**
  - Pin ADC: GPIO32 (ADC1_CHANNEL_4)
  - Configuración: Atenuación 11dB para rango 0-3.3V

### Proyectos de Control

#### Control de Motor Paso a Paso (Talleres/T3.py)
Sistema completo de control de motor paso a paso bipolar:
- **Funcionalidades:**
  - Control de dirección (horario/antihorario)
  - Configuración de secuencias (1 paso, 2 pasos, medio paso)
  - Control de velocidad variable
  - Control mediante 4 botones
- **Conexiones:**
  - Motor: Pines 18, 5, 17, 16
  - Botón horario: GPIO23
  - Botón antihorario: GPIO22
  - Botón velocidad: GPIO21
  - Botón pasos: GPIO19

### Programas de Ejemplo Básicos

- `1-LED.py`: Ejemplo básico que muestra cómo hacer parpadear un LED conectado al pin 2 con un intervalo de 2 segundos.

- `T1.py`: Control de 3 LEDs mediante 2 botones.
  - Funcionalidades:
    - Botón izquierdo: Activa secuencia de LEDs de izquierda a derecha
    - Botón derecho: Activa secuencia de LEDs de derecha a izquierda
    - Ambos botones: Enciende todos los LEDs simultáneamente
  - Conexiones:
    - LED Rojo: GPIO21
    - LED Azul: GPIO22
    - LED Amarillo: GPIO23
    - Botón izquierdo: GPIO18 (con pull-up)
    - Botón derecho: GPIO19

- `T2.py`: Implementación de un display de 7 segmentos.
  - Incluye una función `show()` para mostrar dígitos del 0 al 9
  - Implementa un contador que incrementa y decrementa automáticamente
  - Utiliza los pines GPIO: 22, 23, 4, 16, 17, 21, 19 para los segmentos

### Utilidades

- `esp32_menu.py`: Herramienta de gestión para ESP32 que proporciona una interfaz de línea de comandos con las siguientes funcionalidades:
  - Subir archivo main.py al ESP32
  - Ejecutar main.py en el ESP32
  - Listar archivos en el ESP32
  - Ver el contenido de main.py en el ESP32
  - Detección automática de puertos COM disponibles

### Librerías y Módulos

#### Librerías IoT (lib/)
- `blynk_mqtt.py`: Cliente MQTT para integración con Blynk.Cloud
  - Conexión segura SSL/TLS
  - Manejo automático de reconexión
  - Sincronización de tiempo NTP
  - Callbacks para eventos de conexión/desconexión

- `umqtt/simple.py`: Cliente MQTT simple para MicroPython
  - Implementación ligera del protocolo MQTT
  - Soporte para QoS 0 y 1
  - Conexiones seguras e inseguras
  - Manejo de mensajes y suscripciones

#### Certificados SSL
- `ISRG_Root_X1.der`: Certificado raíz ISRG para conexiones SSL seguras con Blynk.Cloud

### Firmware

- `ESP32_GENERIC-20250809-v1.26.0.bin`: Archivo de firmware MicroPython para ESP32 (versión 1.26.0)

## Instalación y Configuración

### Requisitos Previos
- ESP32 con firmware MicroPython v1.26.0 o superior
- Python 3.7+ en tu computadora
- Conexión WiFi disponible
- Cuenta en Blynk.Cloud (para proyectos IoT)

### Instalación del Firmware
1. Descarga el firmware MicroPython desde [micropython.org](https://micropython.org/download)
2. Flashea el firmware `ESP32_GENERIC-20250809-v1.26.0.bin` en tu ESP32
3. Verifica la instalación conectándote al REPL

### Configuración para Proyectos IoT
1. **Configura Blynk.Cloud:**
   - Crea una cuenta en [Blynk.Cloud](https://blynk.cloud)
   - Usa el template "MQTT Demo" (ID: `TMPL2xWZjZgMt`)
   - Obtén el token de autenticación del dispositivo

2. **Configura las credenciales:**
   - Edita `config.py` con tus credenciales de WiFi
   - Actualiza el token de Blynk en `config.py`

3. **Instala las librerías:**
   ```bash
   # Instala mpremote
   pip3 install --upgrade mpremote

   # Copia las librerías al ESP32
   mpremote cp -r ./lib :
   mpremote cp *.py *.der :
   ```

### Uso de Proyectos Individuales

#### Proyectos de Sensores
- **DHT11**: Ejecuta `Talleres/DHT.py` para monitoreo de temperatura y humedad
- **LM35**: Ejecuta `Talleres/LM35.py` para monitoreo de temperatura con calibración
- **Temperatura Interna**: Ejecuta `Talleres/T4.py` para monitoreo del chip ESP32

#### Proyectos de Control
- **Motor Paso a Paso**: Ejecuta `Talleres/T3.py` para control de motor con botones

#### Proyectos IoT
- **Blynk IoT**: Ejecuta `main.py` para conectar con Blynk.Cloud
- Usa `esp32_menu.py` para gestionar la transferencia de archivos

### Herramientas de Desarrollo
- Utiliza `esp32_menu.py` para gestión fácil de archivos
- Los ejemplos pueden ejecutarse directamente desde el REPL
- Para desarrollo local, usa `micropython main.py` en Linux

## Nota

Este repositorio está en desarrollo activo y se irán agregando más ejemplos y programas para ESP32 utilizando MicroPython.

## Notas Técnicas y Recomendaciones

### Especificaciones de Voltaje
- **Pin VIN**: Máximo 6V (recomendado 5V)
- **Pin 3.3V**: Solo 3.3V puros, no conectar voltajes superiores
- **Pines GPIO**: Todos funcionan a 3.3V, no toleran 5V directamente
- **Protección**: Usar divisores de voltaje para señales de 5V

### Pines ADC Disponibles en ESP32-DevKitC

#### ADC1 (Recomendado - siempre disponible)
- GPIO32 - ADC1_CHANNEL_4
- GPIO33 - ADC1_CHANNEL_5
- GPIO34 - ADC1_CHANNEL_6
- GPIO35 - ADC1_CHANNEL_7
- GPIO36 (VP) - ADC1_CHANNEL_0
- GPIO39 (VN) - ADC1_CHANNEL_3

#### ADC2 (⚠️ NO usar si WiFi está activo)
- GPIO0, GPIO2, GPIO4, GPIO12-15, GPIO25-27

#### Pines Especiales
- **GPIO36 y GPIO39**: Usados internamente para el sensor Hall - NO usar para ADC
- **GPIO0**: Pin de boot - mantener en HIGH durante el arranque

### Configuración de ADC

El ESP32 utiliza un ADC de 12 bits (4096 niveles). La atenuación determina el rango de voltaje que puede medir:

- **Atenuación 0dB**: Rango 100mV ~ 950mV
  ```python
  sensor.atten(ADC.ATTN_0DB)
  factor_conversion = 1.0 / 4095  # Aproximadamente 1V máximo
  ```

- **Atenuación 2.5dB**: Rango 100mV ~ 1250mV
  ```python
  sensor.atten(ADC.ATTN_2_5DB)
  factor_conversion = 1.3 / 4095  # Aproximadamente 1.3V máximo
  ```

- **Atenuación 6dB**: Rango 150mV ~ 1750mV
  ```python
  sensor.atten(ADC.ATTN_6DB)
  factor_conversion = 2.0 / 4095  # Aproximadamente 2V máximo
  ```

- **Atenuación 11dB**: Rango 150mV ~ 2450mV (RECOMENDADO para 0-3.3V)
  ```python
  sensor.atten(ADC.ATTN_11DB)
  factor_conversion = 3.3 / 4095  # Rango completo 0-3.3V
  ```

**Nota:** Para convertir el valor ADC (0-4095) a voltaje, multiplica por el factor de conversión correspondiente.

### Mejores Prácticas
- **Anti-rebote**: Usar delays de 20-50ms en botones para evitar activaciones múltiples
- **Cables largos**: Usar capacitores de desacoplamiento (0.1µF) para señales analógicas
- **Sensores de temperatura**: Mantener alejados del ESP32 para evitar interferencia térmica
- **WiFi y ADC**: Evitar usar ADC2 cuando WiFi esté activo
- **Alimentación estable**: Usar fuentes de alimentación de calidad para lecturas precisas

### Solución de Problemas
- **Lecturas inestables**: Verificar conexiones, usar capacitores de desacoplamiento
- **Errores de conexión WiFi**: Verificar credenciales y señal
- **Problemas MQTT**: Verificar token de Blynk y conexión a internet
- **Sensores no responden**: Verificar alimentación y conexiones

### 🧭 Pines I²C por defecto (recomendados)

| Función         | GPIO       | Descripción        |
| --------------- | ---------- | ------------------ |
| **SDA (Data)**  | **GPIO21** | Línea de datos I²C |
| **SCL (Clock)** | **GPIO22** | Línea de reloj I²C |

### ⚙️ Pines I²C configurables

El ESP32 permite **usar cualquier pin GPIO** (excepto los reservados como 6–11, usados para la memoria flash SPI).

```python
from machine import Pin, I2C

# Crear un objeto I2C en pines personalizados
i2c = I2C(0, scl=Pin(18), sda=Pin(19), freq=100000)
```

---

### ⚠️ Pines a evitar

Evita usar estos pines para I²C:

* **GPIO6–11** → usados internamente para la memoria Flash.
* **GPIO34–39** → son solo de entrada (no sirven como SDA/SCL).
* **GPIO0, 2, 15** → afectan el modo de arranque si se cambian de estado al iniciar.