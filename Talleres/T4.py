"""
Proposito del sensor: Mide la temperatura del nucleo del procesador, no la temperatura ambiente. Es util para:
- Monitorear la carga de trabajo del chip
- Detectar sobrecalentamiento
- Evaluar el rendimiento termico

Limitaciones del Sensor Interno:
 ⚠️ Precision limitada: No es tan preciso como sensores externos dedicados
 ⚠️ No mide temperatura ambiente: Solo mide la temperatura interna del chip
 ⚠️ Influenciado por la carga de trabajo: La temperatura varia segun que tan ocupado este el procesador
"""

from machine import ADC, Pin
from time import sleep
import esp32


def leer_voltaje_promedio(sensor, muestras=10, fc=(3.3 / 4095)):
    suma = 0
    for _ in range(muestras):
        suma += sensor.read()
    promedio = suma / muestras
    return promedio * fc


def leer_temperatura_interna():
    """
    Lee la temperatura interna del ESP32 usando el sensor integrado.
    Retorna la temperatura en grados Celsius.
    """
    try:
        # Leer temperatura en Fahrenheit y convertir a Celsius
        temp_fahrenheit = esp32.raw_temperature()
        temp_celsius = (temp_fahrenheit - 32) / 1.8
        return temp_celsius
    except AttributeError:
        # Si raw_temperature() no esta disponible, usar temprature_sens_read()
        try:
            temp_fahrenheit = esp32.temprature_sens_read()
            temp_celsius = (temp_fahrenheit - 32) / 1.8
            return temp_celsius
        except Exception:
            return None


# Configurar ADC en GPIO32 (ADC1_CHANNEL_4)
sensor = ADC(Pin(32))

# Configurar atenuacion y factor de conversion (12 bits)

"""
# Atenuacion 0dB: 100mV ~ 950mV
sensor.atten(ADC.ATTN_0DB)
factor_conversion = 1.0 / 4095  # Aproximadamente 1V maximo

# Atenuacion 2.5dB: 100mV ~ 1250mV
sensor.atten(ADC.ATTN_2_5DB)
factor_conversion = 1.3 / 4095  # Aproximadamente 1.3V maximo

# Atenuacion 6dB: 150mV ~ 1750mV
sensor.atten(ADC.ATTN_6DB)
factor_conversion = 2.0 / 4095  # Aproximadamente 2V maximo
"""

# Atenuacion 11dB: 150mV ~ 2450mV (RECOMENDADO para 0-3.3V)
sensor.atten(ADC.ATTN_11DB)
factor_conversion = 3.3 / 4095  # Aproximadamente 3.3V maximo

# Configurar ancho de bits a 12 bits (0-4095)
sensor.width(ADC.WIDTH_12BIT)

while True:
    lectura_raw = sensor.read()  # Lee valor de 0-4095
    voltaje = leer_voltaje_promedio(sensor, muestras=10, fc=factor_conversion)

    # Leer temperatura interna del ESP32
    temp_interna = leer_temperatura_interna()

    print(f"Raw: {lectura_raw} | Voltaje: {voltaje:.3f}V", end="")
    if temp_interna is not None:
        print(f" | Temperatura Interna: {temp_interna:.1f}°C")
    else:
        print(" | Temperatura Interna: No disponible")

    sleep(2)
