from machine import Timer
import utime
import display7seg


def temporizador(timer):
    #Variables globales compartidas con el main
    global contador, sentido
    #Logica de la interrupcion
    if sentido:
        contador += 1
    else:
        contador -= 1


def main():
    global contador, sentido

    # Modo debug: True = muestra info por consola sin usar display, False = usa display normal
    DEBUG_MODE = False

    display_pins = (23, 22, 21, 19, 18, 5, 4) #(a, b, c, d, e, f, g)
    transistor_pins = (32, 33, 25, 26)
    # transistor_pins = (26, 25, 33, 32)

    # Solo inicializa el display si no esta en modo debug
    display7 = None
    if not DEBUG_MODE:
        display7 = display7seg.Display(display_pins, transistor_pins=transistor_pins)
        print("Display 7 segmentos inicializado")
    else:
        print("Modo DEBUG activado - Display desactivado")

    #Inicia las variables
    contador = 0
    sentido = True

    tim = Timer(0)
    tim.init(period=500, mode=Timer.PERIODIC, callback=temporizador)
    print("Timer iniciado - Periodo: 500ms")

    ultimo_contador_mostrado = -1
    tiempo_ultimo_debug = utime.ticks_ms()

    while True:
        # Muestra el valor del contador en el display (solo si no esta en debug)
        if not DEBUG_MODE:
            display7.show(contador)
        else:
            # En modo debug, muestra informacion por consola cada 500ms
            tiempo_actual = utime.ticks_ms()
            if utime.ticks_diff(tiempo_actual, tiempo_ultimo_debug) >= 500:
                if contador != ultimo_contador_mostrado:
                    sentido_str = "Incrementando" if sentido else "Decrementando"
                    print("Contador:", contador, "| Sentido:", sentido_str)
                    ultimo_contador_mostrado = contador
                    tiempo_ultimo_debug = tiempo_actual

        #Si contador es nueve coloque el sentido del contador a decrementar
        if contador == 9999:
            sentido = False
            if DEBUG_MODE:
                print("DEBUG: Cambio de sentido a DECREMENTAR (llego a 9999)")

        #Si contador es cero coloque el sentido del contador a incrementar
        if contador == 0:
            sentido = True
            if DEBUG_MODE:
                print("DEBUG: Cambio de sentido a INCREMENTAR (llego a 0)")



#Entry Point
if __name__ == '__main__':
    main()