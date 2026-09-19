"""
Resumen de las Mejoras sobre el codigo original:

- Uso de duty_ns(): El control se hace directamente en nanosegundos, lo que es mas preciso, intuitivo y eficiente.
- Mapeo Lineal: Se reemplaza la formula cuadratica por una funcion de mapeo lineal simple y estandar, que convierte el rango de angulos (0-180) al rango de pulsos (1ms-2ms).
- Logica Separada: Se implementa una logica de control independiente y correcta para el servo de 360 deg, pidiendo al usuario una velocidad en lugar de un angulo.
- Seguridad del Servo: Se utilizan anchos de pulso estandar, protegiendo al servo de posibles danos.
- Manejo de Errores: Se anade un bloque try-except para evitar que el programa se detenga si el usuario introduce un valor no numerico.
- Modularidad: El codigo ahora esta dividido en funciones claras: controlar_servo_180() y controlar_servo_360(). Cada una es responsable de un solo tipo de servo.
- Menu de Seleccion: El bloque if __name__ == '__main__': ahora presenta un menu al usuario. Esto le permite elegir que funcion ejecutar. El programa permanecera en este menu, permitiendote cambiar entre el control de un servo y otro sin necesidad de reiniciar el script.
- Logica Encapsulada: Toda la logica (pines, constantes de pulso, bucles de entrada) esta contenida dentro de su respectiva funcion. Esto significa que si quieres cambiar el pin del servo de 180 deg, solo tienes que modificar la funcion controlar_servo_180().
- Manejo de Salida: He anadido una opcion para escribir "salir" en las funciones de control. Esto te permite salir del bucle de control de un servo y volver al menu principal de forma limpia.
- Liberacion de Recursos (deinit()): Al salir de una funcion de control, se llama a servo.deinit(). Esto es una buena practica en MicroPython, ya que detiene la generacion de la senal PWM y libera los recursos de hardware asociados a ese pin.
- Claridad: El codigo es mucho mas facil de leer y entender. Si un nuevo programador viera el archivo, podria comprender rapidamente la estructura y el proposito de cada parte.

https://controlautomaticoeducacion.com/sistemas-embebidos/micropython/servomotor-raspberry-pi-pico-esp/
"""

from machine import Pin, PWM

# --- Funciones de Utilidad ---


def mapeo(valor, desde_min, desde_max, hasta_min, hasta_max):
    """
    Funcion de ayuda que mapea un valor de un rango numerico a otro.
    Es una replica de la funcion map() de Arduino.
    """
    return (valor - desde_min) * (hasta_max - hasta_min) // (
        desde_max - desde_min
    ) + hasta_min


# --- Modulos de Control para cada Servo ---


def controlar_servo_180():
    """
    Funcion dedicada a inicializar y controlar un servomotor de 180 grados.
    Pide un angulo y lo convierte en un ancho de pulso para posicionar el servo.
    """
    # Constantes especificas para el servo de 180 deg
    PIN_SERVO = 23
    MIN_PULSO_NS = 1000000  # Ancho de pulso para 0 grados (en nanosegundos)
    MAX_PULSO_NS = 2000000  # Ancho de pulso para 180 grados (en nanosegundos)

    print("\n--- Control de Servo 180 deg (Posicion) ---")
    print('Escriba "salir" en cualquier momento para volver al menu principal.')

    # Inicializacion del objeto PWM para el servo
    servo = PWM(Pin(PIN_SERVO), freq=50)

    while True:
        try:
            entrada = input("Ingrese un angulo (0-180): ")

            if entrada.lower() == "salir":
                break

            angulo = int(entrada)

            if 0 <= angulo <= 180:
                # Calcular el ancho de pulso correspondiente al angulo
                duty_ns = mapeo(angulo, 0, 180, MIN_PULSO_NS, MAX_PULSO_NS)
                servo.duty_ns(duty_ns)
                print(f"-> Servo movido a {angulo} deg (pulso: {duty_ns} ns)")
            else:
                print("Error: El angulo debe estar entre 0 y 180.")

        except ValueError:
            print("Error: Entrada no valida. Por favor, ingrese un numero.")

    # Libera el pin del control PWM al salir del bucle
    servo.deinit()
    print("Control del servo de 180 deg finalizado.")


def controlar_servo_360():
    """
    Funcion dedicada a inicializar y controlar un servomotor de 360 grados (rotacion continua).
    Pide una velocidad y la convierte en un ancho de pulso para controlar el giro.
    """
    # Constantes especificas para el servo de 360 deg
    PIN_SERVO = 22
    MIN_PULSO_NS = 1000000  # Maxima velocidad en un sentido (ej. antihorario)
    MAX_PULSO_NS = 2000000  # Maxima velocidad en sentido contrario (ej. horario)
    CENTRO_PULSO_NS = 1500000  # Pulso para detener el motor

    print("\n--- Control de Servo 360 deg (Velocidad) ---")
    print('Escriba "salir" en cualquier momento para volver al menu principal.')

    # Inicializacion del objeto PWM para el servo
    servo = PWM(Pin(PIN_SERVO), freq=50)

    while True:
        try:
            entrada = input("Ingrese velocidad (-100 a 100, 0 para detener): ")

            if entrada.lower() == "salir":
                break

            velocidad = int(entrada)

            if -100 <= velocidad <= 100:
                if velocidad == 0:
                    duty_ns = CENTRO_PULSO_NS
                else:
                    # Mapear la velocidad al rango de pulsos
                    duty_ns = mapeo(velocidad, -100, 100, MIN_PULSO_NS, MAX_PULSO_NS)

                servo.duty_ns(duty_ns)
                print(
                    f"-> Servo ajustado a velocidad {velocidad} (pulso: {duty_ns} ns)"
                )
            else:
                print("Error: La velocidad debe estar entre -100 y 100.")

        except ValueError:
            print("Error: Entrada no valida. Por favor, ingrese un numero.")

    # Libera el pin del control PWM al salir del bucle
    servo.deinit()
    print("Control del servo de 360 deg finalizado.")


# --- Bloque Principal de Ejecucion ---

if __name__ == "__main__":
    while True:
        print("\n==============================================")
        print("    MENU DE CONTROL DE SERVOMOTORES")
        print("==============================================")
        print("1. Controlar Servo de 180 deg (Posicion)")
        print("2. Controlar Servo de 360 deg (Velocidad)")
        print("3. Salir del programa")

        opcion = input("Seleccione una opcion (1, 2 o 3): ")

        if opcion == "1":
            controlar_servo_180()
        elif opcion == "2":
            controlar_servo_360()
        elif opcion == "3":
            print("Programa terminado.")
            break
        else:
            print("Opcion no valida. Por favor, intente de nuevo.")
