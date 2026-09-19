"""
Display 7 Segmentos usando MicroPython
https://controlautomaticoeducacion.com/sistemas-embebidos/micropython/display-7-segmentos-pico/
"""

from machine import Pin  # Importa la clase Pin para controlar los pines GPIO
import utime  # Importa utime para funciones relacionadas con tiempo


class Display:
    def __init__(self, Pins, kind="C"):
        self.kind = kind

        display = list()
        for i in range(7):
            display.append(Pin(Pins[i], Pin.OUT))

        # Tupla con las posiciones del display
        self.display = display

    def show(self, digit):
        bit = 1
        # Display Catodo Comun
        if self.kind.upper() == "C":
            numbers = (
                int("3f", 16),
                int("06", 16),
                int("5b", 16),
                int("4f", 16),
                int("66", 16),
                int("6d", 16),
                int("7d", 16),
                int("07", 16),
                int("7f", 16),
                int("67", 16),
            )

        # Display Anodo Comun
        elif self.kind.upper() == "A":
            numbers = (
                int("40", 16),
                int("79", 16),
                int("24", 16),
                int("30", 16),
                int("19", 16),
                int("12", 16),
                int("02", 16),
                int("78", 16),
                int("00", 16),
                int("18", 16),
            )
        else:
            return

        for i in range(7):
            if (numbers[digit] & bit) == 0:
                self.display[i].off()
            else:
                self.display[i].on()
            bit = bit << 1


def main():
    # Configura los pines del display 7 segmentos
    # Los numeros corresponden a los pines GPIO del ESP32
    display_pins = (22, 23, 4, 16, 17, 21, 19)
    # display_pins = (a, b, c, d, e, f, g)
    display7 = Display(display_pins, 'C')

    # Inicia las variables para el control del contador
    contador = 0  # Valor inicial del contador
    sentido = True  # True para incrementar, False para decrementar

    # Bucle principal del programa
    while True:
        # Muestra el valor del contador en el display
        display7.show(contador)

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
