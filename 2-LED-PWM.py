from machine import Pin, PWM
import time

# Configurar el pin para el LED (puedes cambiar el número según tu conexión)
# Pin común: GPIO 2 (LED integrado en algunas placas ESP32)
LED_PIN = 19

# Crear objeto PWM en el pin del LED
# Frecuencia PWM: 1000 Hz (puedes ajustar según necesites)
led_pwm = PWM(Pin(LED_PIN), freq=1000)

# Función para establecer la intensidad del LED (0-100%)
def set_led_intensity(percentage):
    """
    Establece la intensidad del LED
    percentage: valor entre 0 y 100
    """
    # El duty cycle en ESP32 va de 0 a 1023
    duty = int((percentage / 100) * 1023)
    led_pwm.duty(duty)

# Ejemplo de uso: variar la intensidad gradualmente
def fade_led():
    """Hace un efecto fade (desvanecimiento) en el LED"""
    while True:
        # Aumentar intensidad de 0 a 100%
        for i in range(0, 101, 5):
            set_led_intensity(i)
            time.sleep(0.05)

        # Disminuir intensidad de 100% a 0%
        for i in range(100, -1, -5):
            set_led_intensity(i)
            time.sleep(0.05)

# Para establecer una intensidad fija, por ejemplo 50%:
# set_led_intensity(50)

# Para hacer el efecto fade continuo, descomenta la siguiente línea:
fade_led()
