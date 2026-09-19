from machine import Pin, PWM, time_pulse_us
from time import sleep, sleep_us

# -------------------------
# Configuracion del Servo
# -------------------------
servo = PWM(Pin(13), freq=50)  # servo en GPIO 13

MIN_US = 500      # posicion baja
MAX_US = 2500     # posicion alta extendida

def mover_servo(angulo):
    if angulo < 0:
        angulo = 0
    elif angulo > 180:
        angulo = 180

    us = MIN_US + (angulo / 180) * (MAX_US - MIN_US)
    duty = int((us / 20000) * 1023)
    servo.duty(duty)

def ciclo_servo():
    # ===== BAJAR =====
    for ang in range(190, -1, -5):
        mover_servo(ang)
        sleep(0.02)

    # Mantener abajo 5 segundos
    sleep(5)

    # ===== SUBIR =====
    for ang in range(0, 191, 5):
        mover_servo(ang)
        sleep(0.02)

    sleep(1)  # Pausa ligera


# -------------------------
# Configuracion HC-SR04
# -------------------------
TRIG_PIN = 5
ECHO_PIN = 18

trig = Pin(TRIG_PIN, Pin.OUT)
echo = Pin(ECHO_PIN, Pin.IN)

def medir_distancia_cm():
    trig.value(0)
    sleep_us(5)

    trig.value(1)
    sleep_us(10)
    trig.value(0)

    duracion = time_pulse_us(echo, 1, 30000)

    if duracion < 0:
        return None

    distancia = (duracion / 2) / 29.1
    return distancia


# -------------------------
# Bucle principal
# -------------------------
while True:
    dist = medir_distancia_cm()

    if dist is not None:
        print("Distancia: {:.1f} cm".format(dist))

        # condicion de activacion del servo
        if dist <= 5.0:
            print("Objeto detectado a 5 cm - Activando servo...")
            ciclo_servo()
            print("Servo listo, esperando nueva deteccion...")

    else:
        print("Sin lectura")

    sleep(0.2)