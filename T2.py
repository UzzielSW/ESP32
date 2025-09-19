"""
Display 7 Segmentos usando MicroPython
"""

from machine import Pin  # Importa la clase Pin para controlar los pines GPIO
import utime  # Importa utime para funciones relacionadas con tiempo


def show(digito, display):
    """
    Muestra el digito en el display 7 segmentos

    llamado de la funcion:
    show(digito, display)

    Parametros de entrada:
    digito -> Digito a mostrar
    display -> Lista con los pines del display (Pin.OUT)
    """

    # Tupla con los numeros de un display 7 segmentos catodo comun
    # Cada número hexadecimal representa el patrón de segmentos para cada dígito (0-9)
    # El bit 1 enciende el segmento, el bit 0 lo apaga
    catodo = (
        int("3f", 16),  # Patrón para mostrar 0
        int("06", 16),  # Patrón para mostrar 1
        int("5b", 16),  # Patrón para mostrar 2
        int("4f", 16),  # Patrón para mostrar 3
        int("66", 16),  # Patrón para mostrar 4
        int("6d", 16),  # Patrón para mostrar 5
        int("7d", 16),  # Patrón para mostrar 6
        int("07", 16),  # Patrón para mostrar 7
        int("7f", 16),  # Patrón para mostrar 8
        int("67", 16),  # Patrón para mostrar 9
    )

    bit = 1  # Inicializa el bit de control para el desplazamiento
    for i in range(7):
        # Comprueba cada bit del patrón usando AND para determinar si el segmento debe estar encendido o apagado
        if (catodo[digito] & bit) == 0:
            display[i].off()  # Apaga el segmento si el bit es 0
        else:
            display[i].on()   # Enciende el segmento si el bit es 1
        bit = bit << 1  # Desplaza el bit de control una posición a la izquierda


def main():
    # Configura los pines del display 7 segmentos
    # Los números corresponden a los pines GPIO del ESP32
    display_pins = (22, 23, 4, 16, 17, 21, 19)
    # display_pins = (a, b, c, d, e, f, g)

    # Crea una lista de objetos Pin para cada segmento del display
    display = list()
    for i in range(7):
        display.append(Pin(display_pins[i], Pin.OUT))

    # Inicia las variables para el control del contador
    contador = 0     # Valor inicial del contador
    sentido = True   # True para incrementar, False para decrementar

    # Bucle principal del programa
    while True:
        # Muestra el valor del contador en el display
        show(contador, display)

        # Verifica si incrementa o decrementa el contador
        if sentido:
            contador += 1
        else:
            contador -= 1

        # Si contador es nueve coloque el sentido del contador a decrementar
        if contador == 9:
            sentido = False

        # Si contador es cero coloque el sentido del contador a incrementar
        if contador == 0:
            sentido = True

        # Esperar por 1 segundo
        utime.sleep(1)


if __name__ == "__main__":
    main()
