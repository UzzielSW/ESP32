from machine import ADC, Pin
from time import sleep

sensor = ADC(Pin(34))
sensor.atten(ADC.ATTN_11DB)  # rango 0-3.3V

while True:
    valor = sensor.read()
    humedad = 100 - int((valor / 4095) * 100)
    print("Humedad:", humedad, "%")
    sleep(1)