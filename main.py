from machine import Pin
from time import sleep, ticks_ms, ticks_diff
import dht

NPIN = 23
# Para DHT22, usa: sensor = dht.DHT22(Pin(NPIN))
sensor = dht.DHT11(Pin(NPIN))

print("=== Monitor DHT11 - Temperatura y Humedad ===")
print("Presiona Ctrl+C para ver estadisticas\n")

# Estadisticas basicas
lecturas_exitosas = 0
lecturas_fallidas = 0

# Variables de estadisticas avanzadas
temp_max = -999
temp_min = 999
hum_max = 0
hum_min = 100
lecturas = 0
suma_temp = 0
suma_hum = 0

try:
    while True:
        try:
            # Medir tiempo de lectura
            inicio = ticks_ms()

            # Realizar medicion
            sensor.measure()

            # Leer datos
            temperatura = sensor.temperature()  # en  degC
            humedad = sensor.humidity()         # en %

            # Calcular tiempo de lectura
            tiempo = ticks_diff(ticks_ms(), inicio)

            # Actualizar contadores
            lecturas_exitosas += 1
            lecturas += 1

            # Actualizar estadisticas
            suma_temp += temperatura
            suma_hum += humedad

            if temperatura > temp_max:
                temp_max = temperatura
            if temperatura < temp_min:
                temp_min = temperatura
            if humedad > hum_max:
                hum_max = humedad
            if humedad < hum_min:
                hum_min = humedad

            # Calcular promedios
            temp_prom = suma_temp / lecturas
            hum_prom = suma_hum / lecturas

            # Calcular punto de rocio (Dew Point) - Formula aproximada
            punto_rocio = temperatura - ((100 - humedad) / 5)

            # Mostrar datos con estadisticas
            print(f"[{lecturas:04d}] Temp: {temperatura} degC (Min:{temp_min} Max:{temp_max} Prom:{temp_prom:.1f})")
            print(f"        Hum: {humedad}% (Min:{hum_min} Max:{hum_max} Prom:{hum_prom:.1f})")
            print(f"        Punto de Rocio: {punto_rocio:.1f} degC | Tiempo: {tiempo}ms")

            # Indice de confort termico (Heat Index)
            if temperatura >= 27:
                sensacion = "Caluroso [?]"
            elif temperatura >= 20:
                sensacion = "Confortable [?]"
            else:
                sensacion = "Fresco ?"

            print(f"        Sensacion: {sensacion}")

            # Alertas
            if humedad > 70:
                print("        [!]  Humedad alta - Riesgo de moho")
            elif humedad < 30:
                print("        [!]  Humedad baja - Ambiente seco")

            print("-" * 50)

        except OSError as e:
            lecturas_fallidas += 1
            print(f"[X] Error de lectura: {e}")
            print(f"Intentos fallidos: {lecturas_fallidas}")

        # DHT11 requiere minimo 2 segundos entre lecturas
        sleep(2)

except KeyboardInterrupt:
    print("\n\n" + "="*50)
    print("=== ESTADISTICAS FINALES ===")
    print("="*50)
    print(f"Lecturas totales: {lecturas}")
    print(f"Lecturas exitosas: {lecturas_exitosas}")
    print(f"Lecturas fallidas: {lecturas_fallidas}")
    print("\nTemperatura:")
    print(f"  Minima: {temp_min} degC")
    print(f"  Maxima: {temp_max} degC")
    print(f"  Promedio: {temp_prom:.2f} degC")
    print(f"  Variacion: {temp_max - temp_min} degC")
    print("\nHumedad:")
    print(f"  Minima: {hum_min}%")
    print(f"  Maxima: {hum_max}%")
    print(f"  Promedio: {hum_prom:.2f}%")
    print(f"  Variacion: {hum_max - hum_min}%")
    print("="*50)