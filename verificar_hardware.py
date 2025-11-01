"""
Script para verificar hardware básico del ESP32
Ejecutar antes del diagnóstico I2C para verificar conexiones básicas
"""

from machine import Pin
import time

print("=== VERIFICACIÓN DE HARDWARE ESP32 ===")
print()

# Función para verificar pines GPIO
def verificar_pin_gpio(pin_num, nombre="GPIO"):
    try:
        pin = Pin(pin_num, Pin.IN)
        valor = pin.value()
        print(f"{nombre}{pin_num}: {valor} ({'HIGH' if valor else 'LOW'})")
        return valor
    except Exception as e:
        print(f"{nombre}{pin_num}: ERROR - {e}")
        return None

print("=== ESTADO DE PINES GPIO ===")
print("Verificando pines comunes para I2C:")
pines_i2c = [21, 22, 26, 27, 16, 17, 18, 19, 4, 5, 12, 13, 14, 15]

for pin in pines_i2c:
    verificar_pin_gpio(pin)

print("\n=== VERIFICACIÓN DE ALIMENTACIÓN ===")
print("Verificando pines de alimentación:")

# Verificar pines de alimentación (estos deberían estar HIGH)
pines_alimentacion = [3, 5]  # 3.3V y 5V (si está disponible)
for pin in pines_alimentacion:
    try:
        pin_obj = Pin(pin, Pin.IN)
        valor = pin_obj.value()
        print(f"Pin {pin} (alimentación): {valor}")
    except:
        print(f"Pin {pin}: No disponible o error")

print("\n=== PRUEBA DE PINES COMO SALIDAS ===")
print("Probando algunos pines como salidas para verificar funcionamiento:")

pines_prueba = [2, 4, 5]  # Pines que generalmente tienen LED o son seguros
for pin in pines_prueba:
    try:
        pin_obj = Pin(pin, Pin.OUT)
        print(f"Probando GPIO{pin}:")

        # Encender
        pin_obj.value(1)
        time.sleep(0.1)
        print(f"  HIGH: {pin_obj.value()}")

        # Apagar
        pin_obj.value(0)
        time.sleep(0.1)
        print(f"  LOW: {pin_obj.value()}")

        # Volver a entrada
        pin_obj = Pin(pin, Pin.IN)

    except Exception as e:
        print(f"  GPIO{pin}: ERROR - {e}")

print("\n=== VERIFICACIÓN DE PULL-UPS INTERNOS ===")
print("Probando pull-ups internos en pines I2C:")

for pin in [21, 22]:
    try:
        # Sin pull-up
        pin_sin = Pin(pin, Pin.IN)
        valor_sin = pin_sin.value()

        # Con pull-up
        pin_con = Pin(pin, Pin.IN, Pin.PULL_UP)
        valor_con = pin_con.value()

        print(f"GPIO{pin}:")
        print(f"  Sin pull-up: {valor_sin}")
        print(f"  Con pull-up: {valor_con}")
        print(f"  Pull-up funciona: {'Sí' if valor_con > valor_sin else 'No'}")

    except Exception as e:
        print(f"GPIO{pin}: ERROR - {e}")

print("\n=== INFORMACIÓN DEL SISTEMA ===")
try:
    import sys
    print(f"Plataforma: {sys.platform}")
    print(f"Versión MicroPython: {sys.version}")
except:
    print("No se pudo obtener información del sistema")

print("\n=== FIN DE VERIFICACIÓN DE HARDWARE ===")
print("\nSi todos los pines muestran valores consistentes,")
print("el problema probablemente está en las conexiones I2C específicas.")
print("Ejecuta 'diagnostico_i2c.py' para el diagnóstico completo.")
