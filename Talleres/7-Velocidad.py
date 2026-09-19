# https://controlautomaticoeducacion.com/sistemas-embebidos/micropython/interrupciones-2/

from machine import Pin, PWM, ADC, disable_irq, enable_irq
from utime import sleep_ms, ticks_ms, ticks_diff


def leer_voltaje_promedio(potenciometro, muestras=10, fc=(3.3 / 4095)):
    suma = 0
    for _ in range(muestras):
        suma += potenciometro.read()
    promedio = suma / muestras
    return promedio * fc


def encoder_handler(pin):
    global paso
    paso += 1


def main():
    print("Iniciando control de motor ESP32...(P)")

    frequency = 10000  # 10Khz
    sentido = True  # Sentido derecha
    global paso
    paso = 0

    # Configuracion del calculo de RPM
    pulsos_por_vuelta = int(
        input("Ingrese el numero de aspas del encoder: ")
    )  # Numero de aspas/dientes del encoder
    alpha_rpm = 0.3  # Suavizado exponencial para RPM (0-1)
    rpm_filtrada = 0.0

    print(f"Sentido inicial: {'Derecha' if sentido else 'Izquierda'}")

    # Configuracion para ESP32
    potenciometro = ADC(Pin(34))
    potenciometro.atten(ADC.ATTN_11DB)
    factor_conversion = 3.3 / 4095  # Aproximadamente 3.3V maximo
    potenciometro.width(ADC.WIDTH_12BIT)

    r_pwm = PWM(Pin(23), frequency)  # PWM derecha
    l_pwm = PWM(Pin(22), frequency)  # PWM izquierda

    boton = Pin(21, Pin.IN, Pin.PULL_UP)

    encoder = Pin(19, Pin.IN)
    encoder.irq(trigger=Pin.IRQ_FALLING, handler=encoder_handler)
    timer_start = ticks_ms()

    # Proteccion: Motor 3-6V, bateria 9V
    # Limitar duty maximo para no exceder 6V efectivos
    voltaje_bateria = 9.0  # Voltaje de la bateria
    # voltaje_max_motor = 6.0  # Voltaje maximo del motor
    voltaje_max_motor = 5.9  # Voltaje maximo del motor
    factor_limite = voltaje_max_motor / voltaje_bateria  # ~0.667 = 66.7%
    duty_maximo_protegido = int(1023 * factor_limite)  # ~682

    print("Configuracion completada. Presione el boton para cambiar sentido...")

    contador_debug = 0  # Para mostrar info periodicamente

    while True:
        # Pregunta por el boton
        if not boton():
            while not boton():
                pass
            sleep_ms(20)  # Anti-Rebote
            sentido = not sentido
            print(f"Cambio de sentido: {'Derecha' if sentido else 'Izquierda'}")

        # Aplica el PWM al motor
        velocidad_volt = leer_voltaje_promedio(
            potenciometro, muestras=10, fc=factor_conversion
        )

        # Convertir voltaje a duty cycle (0-1023 para ESP32)
        velocidad_duty = int((velocidad_volt / 3.3) * 1023)

        # LIMITAR duty cycle para proteger motor de sobrevoltaje
        if velocidad_duty > duty_maximo_protegido:
            velocidad_duty = duty_maximo_protegido

        if sentido:
            r_pwm.duty(velocidad_duty)
            l_pwm.duty(0)
        else:
            r_pwm.duty(0)
            l_pwm.duty(velocidad_duty)

        timer_elapsed = ticks_diff(ticks_ms(), timer_start)

        if timer_elapsed >= 1000:
            # Calculo de RPM usando tiempo real transcurrido y suavizado
            state = disable_irq()
            pulsos = paso
            paso = 0
            enable_irq(state)

            # RPM instantanea: (pulsos / pulsos_por_vuelta) vueltas en 'timer_elapsed' ms
            # RPM = vueltas_por_ms * 60000
            if timer_elapsed > 0 and pulsos_por_vuelta > 0:
                rpm_instantanea = (pulsos * 60000) / (pulsos_por_vuelta * timer_elapsed)
            else:
                rpm_instantanea = 0.0

            # Suavizado exponencial para estabilizar la lectura
            rpm_filtrada = (alpha_rpm * rpm_instantanea) + (
                (1 - alpha_rpm) * rpm_filtrada
            )

            timer_start = ticks_ms()
            print(f"Velocidad: {rpm_filtrada:.1f} RPM")

        # Mostrar informacion de debug cada 1000 ciclos
        contador_debug += 1
        if contador_debug >= 1000:
            print(
                f"Debug - Voltaje: {velocidad_volt:.2f}V, Duty: {velocidad_duty}, Sentido: {'Derecha' if sentido else 'Izquierda'}, Velocidad: {rpm_filtrada:.1f} RPM"
            )

            contador_debug = 0

        sleep_ms(5)


if __name__ == "__main__":
    main()
