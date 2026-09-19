"""
Control de un Motor Paso a Paso Bipolar con un ESP32

Crear un programa en ESP32 usando el driver UNL2003 y el Motor paso a paso 28BYJ-48 que sea capaz de detectar el cambio en 4 pulsadores. Un pulsador servira para hacer el giro sentido horario, otro pulsador hara el giro anti horario, otro pulsador cambiara la secuencia de pasos para 1, 2 o medio paso y el ultimo pulsador modificara la velocidad del motor.
https://controlautomaticoeducacion.com/sistemas-embebidos/micropython/motores-paso-a-paso-pap/
"""

from machine import Pin
import utime

# Constantes
SENTIDO_HORARIO = True
SENTIDO_ANTIHORARIO = False
ANTIREBOTE = 20


def envia_pasos(paso, tipo, bobinas):
    """
    Controla la activacion de las bobinas del motor.

    Args:
        paso (int): Paso actual en la secuencia
        tipo (tuple): Secuencia de pasos a utilizar
        bobinas (list): Lista de pines de las bobinas
    """

    # realiza los cambios en cada paso segun la secuencia
    bit = 1
    for i in range(4):
        if (tipo[paso] & bit) == 0:
            bobinas[i].off()
        else:
            bobinas[i].on()
        bit = bit << 1


def main():
    # Define los pines de los 4 botones ESP32
    boton_horario = Pin(23, Pin.IN, Pin.PULL_UP)
    boton_antihorario = Pin(22, Pin.IN, Pin.PULL_UP)
    boton_velocidad = Pin(21, Pin.IN, Pin.PULL_UP)
    boton_pasos = Pin(19, Pin.IN, Pin.PULL_UP)

    # Define los pines del Motor PaP
    motor_pins = (18, 5, 17, 16)

    # Configura las GPIO como Salidas
    bobinas = list()
    for i in motor_pins:
        bobinas.append(Pin(i, Pin.OUT))

    # Configura las secuencia de los pasos

    # Secuencia a 1 paso
    un_paso = (int("1000", 2), int("0100", 2), int("0010", 2), int("0001", 2))

    # Secuencia a 2 pasos
    dos_pasos = (int("1100", 2), int("0110", 2), int("0011", 2), int("1001", 2))

    # Secuencia a 1/2 paso
    medio_paso = (
        int("1000", 2),
        int("1100", 2),
        int("0100", 2),
        int("0110", 2),
        int("0010", 2),
        int("0011", 2),
        int("0001", 2),
        int("1001", 2),
    )

    # variables del programa
    sentido = SENTIDO_HORARIO
    velocidad = (5, 10, 30, 100, 500)  # Velocidades
    configuracion = 1  # Selecciona los pasos
    contador_pasos = 0  # cuenta del paso actual
    contador_velocidad = 0
    cantidad_pasos = 3

    while True:
        # Giro en Sentido Horario
        if not boton_horario.value():
            # Permite controlar el dejar presionado el boton indefinidamente
            while not boton_horario.value():
                # espera hasta soltar el boton
                pass
            utime.sleep_ms(ANTIREBOTE)  # Anti-Rebote
            print("Sentido: Horario")
            sentido = SENTIDO_HORARIO
            contador_pasos = -1  # para que inice en la primera posicion

        # Giro en Sentido AntiHorario
        if not boton_antihorario.value():
            while not boton_antihorario.value():
                # espera hasta soltar el boton
                pass
            utime.sleep_ms(ANTIREBOTE)  # Anti-Rebote
            print("Sentido: Antihorario")
            sentido = SENTIDO_ANTIHORARIO
            contador_pasos = cantidad_pasos  # para que inicie en la ultima posicion

        # Cambio de la secuencia de pasos
        if not boton_pasos.value():  # Recordar que los objetos pin son invocables.
            while not boton_pasos.value():
                # esperar hasta soltar el boton
                pass
            utime.sleep_ms(ANTIREBOTE)  # Anti-Rebote
            print(f"Cambio de secuencia de pasos: {configuracion}")
            configuracion += 1
            if configuracion > 3:
                configuracion = 1

            # Corrige el contador de pasos si pasamos de medio paso a 1 o 2 pasos ya que medio paso tiene mas pasos permitiendo cuidar no salirse de rango
            if configuracion != 3 and contador_pasos > 3:
                contador_pasos = contador_pasos - 4

        # Cambio de la velocidad del motor
        if not boton_velocidad.value():
            # esperar hasta soltar el boton
            while not boton_velocidad.value():
                pass
            utime.sleep_ms(ANTIREBOTE)  # Anti-Rebote
            print(f"Cambio de velocidad: {velocidad[contador_velocidad]} ms")
            contador_velocidad += 1
            if contador_velocidad > 4:
                contador_velocidad = 0

        # *****  Logica de los Contadores ****#
        if sentido:
            contador_pasos += 1
            if contador_pasos > cantidad_pasos:
                contador_pasos = 0
        else:
            contador_pasos -= 1
            if contador_pasos < 0:
                contador_pasos = cantidad_pasos

        # *****  Logica de los Pasos ****#
        if configuracion == 1:
            envia_pasos(contador_pasos, un_paso, bobinas)
            cantidad_pasos = 3
        elif configuracion == 2:
            envia_pasos(contador_pasos, dos_pasos, bobinas)
            cantidad_pasos = 3
        elif configuracion == 3:
            envia_pasos(contador_pasos, medio_paso, bobinas)
            cantidad_pasos = 7

        # Velocidad
        utime.sleep_ms(velocidad[contador_velocidad])


if __name__ == "__main__":
    main()
