import display7seg
import uselect
import sys


def main():
    # Modo debug: True = muestra info por consola sin usar display, False = usa display normal
    DEBUG_MODE = False

    display_pins = (23, 22, 21, 19, 18, 5, 4) #(a, b, c, d, e, f, g)
    transistor_pins = (32, 33, 25, 26)

    # Solo inicializa el display si no esta en modo debug
    display7 = None
    if not DEBUG_MODE:
        display7 = display7seg.Display(display_pins, transistor_pins=transistor_pins)
        print("Display 7 segmentos inicializado")
    else:
        print("Modo DEBUG activado - Display desactivado")

    print("Sistema listo. Ingrese numeros entre 0 y 9999")
    print("Escriba el numero y presione Enter para actualizar el display")

    # Variable para almacenar el numero actual a mostrar
    numero_actual = 0

    # Poll para verificar entrada de manera no bloqueante
    try:
        poll = uselect.poll()
        poll.register(sys.stdin, uselect.POLLIN)
        usar_poll = True
    except:
        # Si uselect no esta disponible, usar metodo alternativo
        usar_poll = False
        print("Nota: uselect no disponible, usando metodo alternativo")

    buffer_entrada = ""

    # Ciclo infinito para actualizar display y recibir entrada
    while True:
        try:
            # Actualiza el display constantemente (necesario para multiplexacion)
            if not DEBUG_MODE:
                display7.show(numero_actual)

            # Verifica si hay entrada disponible (no bloqueante)
            if usar_poll:
                if poll.poll(0):
                    # Lee un caracter
                    char = sys.stdin.read(1)

                    if char == '\n' or char == '\r':
                        # Enter presionado, procesa la entrada
                        if buffer_entrada:
                            try:
                                numero = int(buffer_entrada)

                                # Valida que el numero este en el rango permitido
                                if numero < 0 or numero > 9999:
                                    print(f"Error: El numero {numero} esta fuera del rango permitido (0-9999)")
                                else:
                                    numero_actual = numero
                                    print(f"Numero actualizado: {numero_actual}")

                                buffer_entrada = ""
                            except ValueError:
                                print("Error: Por favor ingrese un numero valido")
                                buffer_entrada = ""
                    elif char == '\x08' or char == '\x7f':  # Backspace
                        # Elimina el ultimo caracter del buffer
                        if buffer_entrada:
                            buffer_entrada = buffer_entrada[:-1]
                    else:
                        # Agrega el caracter al buffer
                        buffer_entrada += char
            else:
                # Metodo alternativo: actualizar display y verificar entrada periodicamente
                # Nota: Este metodo requiere que el usuario ingrese el numero cuando el programa
                # este esperando, pero el display se mantendra actualizado
                pass

        except KeyboardInterrupt:
            print("\nPrograma interrumpido por el usuario")
            break
        except Exception as e:
            print(f"Error inesperado: {e}")



#Entry Point
if __name__ == '__main__':
    main()