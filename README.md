# Proyectos MicroPython para ESP32

Este repositorio contiene una colección de programas desarrollados en MicroPython para la placa ESP32. Incluye ejemplos básicos y utilidades para el desarrollo con microcontroladores ESP32.

## Estructura del Proyecto

### Archivos Principales

- `main.py`: Programa principal que se ejecuta automáticamente después del boot. Actualmente contiene un ejemplo básico de parpadeo de LED conectado al pin 25.

- `boot.py`: Archivo que se ejecuta en el arranque del ESP32. Este archivo puede contener configuraciones iniciales necesarias.

### Programas de Ejemplo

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

### Firmware

- `ESP32_GENERIC-20250809-v1.26.0.bin`: Archivo de firmware MicroPython para ESP32 (versión 1.26.0)

## Uso

1. Asegúrate de tener el firmware MicroPython instalado en tu ESP32
2. Utiliza el script `esp32_menu.py` para gestionar la transferencia y ejecución de programas
3. Los ejemplos pueden ser copiados al ESP32 y ejecutados como `main.py` o directamente desde el REPL

## Nota

Este repositorio está en desarrollo activo y se irán agregando más ejemplos y programas para ESP32 utilizando MicroPython.