"""
+-------------------------------------+
|        ESP32-DevKitC                |
|                                     |
|  5V ?--------+----------?           |
|              |          |           |
|         +----+------+   ?           |
|         |   LM35    |  0.1?F        |
|         |  1  2  3  |  ===          |
|         +--+--+--+--+   |           |
|            |  |  |      |           |
|       +5V -+  |  +- GND-+---? GND   |
|               |                     |
|               +-------------? GPIO34|
|                                     |
+-------------------------------------+
Para entornos ruidosos, se recomienda agregar un Capacitor de Desacople de 0.1 ?F desde V+ hacia GND para bypass de la fuente de alimentacion
Cuando usarlo?

- Si hay motores, reles o WiFi activo
- Si los cables son largos (>10cm)
- Si las lecturas son inestables

Recomendaciones:
[?] Manten el sensor alejado del ESP32 para evitar que el calor del microcontrolador afecte las lecturas
[?] Usa cables de al menos 5-10 cm
[?] Si es posible, coloca el LM35 fuera de la placa de pruebas
"""

from machine import ADC, Pin
from time import sleep, time
import json

# ========== CONSTANTES DE CONFIGURACION ==========
GPIO_SENSOR = 34                    # Pin ADC (ADC1_CHANNEL_6)
MUESTRAS_PROMEDIO = 10              # Numero de muestras para promediar
PAUSA_LECTURA = 2                   # Segundos entre lecturas
VOLTAJE_MAX = 1.1                   # Voltios (atenuacion 2.5dB - rango real 0-1.1V)
RESOLUCION_ADC = 4096               # 12 bits (2^12 = 4096)
FACTOR_VOLTAJE = VOLTAJE_MAX / RESOLUCION_ADC
FACTOR_TEMPERATURA = 100            # LM35: 10mV/ degC -> 100 degC/V
OFFSET_TEMPERATURA = 2.63           # Offset de calibracion (ajustar si es necesario)

# ========== CONFIGURACION DEL ADC ==========
sensor_lm35 = ADC(Pin(GPIO_SENSOR))
sensor_lm35.atten(ADC.ATTN_2_5DB)   # Rango 100mV ~ 1250mV
sensor_lm35.width(ADC.WIDTH_12BIT)  # Resolucion 12 bits

# ========== REGISTRO DE DATOS ==========
registro_temperaturas = []

# ========== FUNCIONES ==========
def leer_temperatura():
    """
    Lee temperatura del LM35 con promedio de muestras.
    Retorna: (voltaje, celsius, fahrenheit)
    """
    suma = 0
    for _ in range(MUESTRAS_PROMEDIO):
        suma += sensor_lm35.read()
        sleep(0.01)

    promedio_raw = suma / MUESTRAS_PROMEDIO
    voltaje = promedio_raw * FACTOR_VOLTAJE
    celsius = (voltaje * FACTOR_TEMPERATURA) + OFFSET_TEMPERATURA
    fahrenheit = (celsius * 9/5) + 32

    return voltaje, celsius, fahrenheit


def calibrar_sensor(temperatura_real):
    """
    Calibra el offset del sensor comparando con una temperatura conocida.
    Usar con agua con hielo (0 degC) o temperatura ambiente conocida.
    """
    global OFFSET_TEMPERATURA

    print(f"\nCalibrando sensor...")
    print(f"Temperatura real conocida: {temperatura_real} degC")

    # Tomar varias muestras para calibracion
    muestras_calibracion = 20
    suma_temp = 0

    for i in range(muestras_calibracion):
        voltaje, celsius, fahrenheit = leer_temperatura()
        suma_temp += celsius
        print(f"Muestra {i+1}/{muestras_calibracion}: {celsius:.2f} degC")
        sleep(0.5)

    temp_medida = suma_temp / muestras_calibracion
    offset_calculado = temperatura_real - temp_medida

    print(f"\nResultados de calibracion:")
    print(f"  Temperatura medida: {temp_medida:.2f} degC")
    print(f"  Temperatura real: {temperatura_real} degC")
    print(f"  Offset calculado: {offset_calculado:.2f} degC")

    # Actualizar offset
    OFFSET_TEMPERATURA = offset_calculado
    print(f"  Offset actualizado: {OFFSET_TEMPERATURA:.2f} degC")

    return offset_calculado


def guardar_registro():
    """
    Guarda el registro de temperaturas en formato JSON.
    """
    try:
        datos = {
            "configuracion": {
                "gpio": GPIO_SENSOR,
                "muestras_promedio": MUESTRAS_PROMEDIO,
                "pausa_lectura": PAUSA_LECTURA,
                "offset_temperatura": OFFSET_TEMPERATURA
            },
            "lecturas": registro_temperaturas,
            "total_lecturas": len(registro_temperaturas)
        }

        with open('registro_temperaturas.json', 'w') as archivo:
            json.dump(datos, archivo)

        print(f"\nRegistro guardado: {len(registro_temperaturas)} lecturas")
        print("  Archivo: registro_temperaturas.json")

    except Exception as e:
        print(f"\nError al guardar registro: {e}")


# ========== MENU PRINCIPAL ==========
def mostrar_menu():
    """Muestra el menu principal"""
    print("\n" + "="*50)
    print("MONITOR DE TEMPERATURA LM35")
    print("="*50)
    print("1. Iniciar monitoreo continuo")
    print("2. Calibrar sensor")
    print("3. Mostrar estadisticas")
    print("4. Salir")
    print("="*50)

def mostrar_estadisticas():
    """Muestra estadisticas de las lecturas"""
    if not registro_temperaturas:
        print("ERROR: No hay lecturas registradas")
        return

    temps = [lectura['celsius'] for lectura in registro_temperaturas]
    voltajes = [lectura['voltaje'] for lectura in registro_temperaturas]

    print(f"\nESTADISTICAS ({len(registro_temperaturas)} lecturas):")
    print(f"  Temperatura:")
    print(f"    Minima: {min(temps):.2f} degC")
    print(f"    Maxima: {max(temps):.2f} degC")
    print(f"    Promedio: {sum(temps)/len(temps):.2f} degC")
    print(f"  Voltaje:")
    print(f"    Minimo: {min(voltajes):.3f}V")
    print(f"    Maximo: {max(voltajes):.3f}V")
    print(f"    Promedio: {sum(voltajes)/len(voltajes):.3f}V")

def monitoreo_continuo():
    """Inicia el monitoreo continuo"""
    print("\nIniciando monitoreo continuo...")
    print("Presiona Ctrl+C para detener\n")

    try:
        while True:
            voltaje, celsius, fahrenheit = leer_temperatura()

            # Almacenar en registro
            registro_temperaturas.append({
                "timestamp": time(),
                "voltaje": round(voltaje, 3),
                "celsius": round(celsius, 2),
                "fahrenheit": round(fahrenheit, 2)
            })

            # Mostrar en consola
            print(f"Voltaje: {voltaje:.3f}V | "
                  f"Temp: {celsius:6.2f} degC | {fahrenheit:6.2f} degF")

            sleep(PAUSA_LECTURA)

    except KeyboardInterrupt:
        print("\n\nMonitoreo detenido")
        guardar_registro()

# ========== BUCLE PRINCIPAL ==========
while True:
    mostrar_menu()

    try:
        opcion = input("\nSelecciona una opcion (1-4): ").strip()

        if opcion == "1":
            monitoreo_continuo()
        elif opcion == "2":
            print("\nPara calibrar necesitas una temperatura conocida:")
            print("  - Agua con hielo: 0 degC")
            print("  - Temperatura ambiente: 20-25 degC")
            print("  - Agua hirviendo: 100 degC (cuidado!)")

            temp_real = input("\nIngresa la temperatura real conocida ( degC): ")
            try:
                temp_real = float(temp_real)
                calibrar_sensor(temp_real)
            except ValueError:
                print("ERROR: Ingresa un numero valido")
        elif opcion == "3":
            mostrar_estadisticas()
        elif opcion == "4":
            print("\nHasta luego!")
            break
        else:
            print("ERROR: Opcion no valida. Selecciona 1-4")

    except KeyboardInterrupt:
        print("\n\nHasta luego!")
        break
    except Exception as e:
        print(f"ERROR: {e}")