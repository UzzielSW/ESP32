"""
Control de LEDs con ESP32
------------------------
Este programa controla 3 LEDs (rojo, azul y amarillo) usando 2 botones en un ESP32.

Funcionalidad:
- Botón izquierdo: Activa secuencia de LEDs de izquierda a derecha
- Botón derecho: Activa secuencia de LEDs de derecha a izquierda
- Ambos botones: Enciende todos los LEDs simultáneamente

Los LEDs están conectados a los pines:
- LED Rojo: GPIO21
- LED Azul: GPIO22
- LED Amarillo: GPIO23

Los botones están conectados a:
- Botón izquierdo: GPIO18 (con pull-up)
- Botón derecho: GPIO19
"""

from machine import Pin
import utime

def main():
    # Salidas GPIO ESP32
    led_amarillo = Pin(23, Pin.OUT)
    led_azul     = Pin(22, Pin.OUT)
    led_rojo     = Pin(21, Pin.OUT)
    
    # Entradas GPIO ESP32
    boton_izquierda = Pin(18, Pin.IN, Pin.PULL_UP)
    boton_derecha   = Pin(19, Pin.IN)

    # Almaceno los leds en una lista
    leds = [led_rojo, led_azul, led_amarillo]
    
    #variables de desplazamiento
    izquierda = True
    derecha   = False
    
    for i in range(3):
        leds[i].off()

    #Ciclo infinito
    while True:
        #Si presiona el botón de la izquierda
        if boton_izquierda.value() == 0:
            izquierda = True
            derecha   = False
            
        #Si presiona el botón de la derecha
        if boton_derecha.value() == 1:
            izquierda = False
            derecha   = True
            
        #Si presiona ambos botones
        if boton_izquierda.value() == 0 and boton_derecha.value() == 1 :
            izquierda = True
            derecha   = True
        
        #Rotación de leds a la izquierda
        if izquierda and not derecha:
            for i in range(3):
                leds[i].on()
                utime.sleep_ms(100)
                leds[i].off()
                utime.sleep_ms(100)
                
        #Rotación de leds a la derecha
        if not izquierda and derecha:
            for i in range(2,-1,-1):
                leds[i].on()
                utime.sleep_ms(100)
                leds[i].off()
                utime.sleep_ms(100)
                
        if izquierda and derecha:
            for i in range(3):
                leds[i].on()
                
if __name__ == '__main__':
    main()
