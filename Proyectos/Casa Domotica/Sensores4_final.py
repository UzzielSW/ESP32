"""
Proyecto: Casa Domotica (maqueta)
! aqui documentacion sobre las partes importantes: pines utilizados, sensores configurados, etc. No borrar esta linea.
DHT11: GPIO 4 (ESP32 DevKitC)
OLED: I2C - SCL: GPIO 23, SDA: GPIO 22
Buzzer Activo: GPIO 18 (ESP32 DevKitC)
LDR: GPIO 34 (ESP32 DevKitC - Solo entrada ADC)
LED/Luz LDR: GPIO 2 (ESP32 DevKitC)
Motor DC: GPIO 19 (PWM)
PIR HC-SR501: GPIO 5 (ESP32 DevKitC - Entrada digital)
Luces PIR: GPIO 21 (ESP32 DevKitC - Salida digital, transistor 2N2222)
MQ-2 (salida digital): GPIO 27 (ESP32 DevKitC - Entrada digital)
Sensor Humedad Suelo: GPIO 32 (ESP32 DevKitC - Solo entrada ADC)
"""

from machine import Pin, I2C, ADC, PWM
from utime import sleep_ms, ticks_ms, ticks_diff
from ssd1306 import SSD1306_I2C
import framebuf
import dht
from assets import *


class DHT11Sensor:
    def __init__(self, pin_num, tiempo_min_lectura=2000):
        """
        Inicializa el sensor DHT11.
        Args:
            pin_num (int): Numero del pin GPIO donde esta conectado el sensor
            tiempo_min_lectura (int): Tiempo minimo en ms entre lecturas (default: 2000ms)
        """
        self.sensor = dht.DHT11(Pin(pin_num))
        self.tiempo_min_lectura = tiempo_min_lectura
        self.ultima_lectura = 0
        self.temperatura = None
        self.humedad = None

    def leer(self):
        """
        Lee temperatura y humedad del sensor DHT11.
        Respeta el tiempo minimo entre lecturas y maneja errores.

        Returns:
            tuple: (temperatura, humedad) o (None, None) si hay error
        """
        tiempo_actual = ticks_ms()
        tiempo_transcurrido = ticks_diff(tiempo_actual, self.ultima_lectura)

        # Verificar si ha pasado el tiempo minimo entre lecturas
        if tiempo_transcurrido < self.tiempo_min_lectura:
            # Retornar los ultimos valores validos si estan disponibles
            return (self.temperatura, self.humedad)

        try:
            # Realizar medicion
            self.sensor.measure()

            # Leer datos
            self.temperatura = self.sensor.temperature()  # en  degC
            self.humedad = self.sensor.humidity()  # en %

            # Actualizar tiempo de ultima lectura exitosa
            self.ultima_lectura = ticks_ms()

            return (self.temperatura, self.humedad)

        except OSError:
            # Retornar los ultimos valores validos si estan disponibles
            # o None si nunca se ha leido correctamente
            return (self.temperatura, self.humedad)


class LDRSensor:
    """
    Clase para manejar un sensor LDR (Light Dependent Resistor).
    Configurado con divisor de voltaje (LDR a 3.3V, resistencia 10kOhm a GND).
    """

    def __init__(self, pin_num, umbral_oscuridad=1500, muestras=5):
        """
        Inicializa el sensor LDR.

        Args:
            pin_num (int): Numero del pin GPIO ADC donde esta conectado el LDR
            umbral_oscuridad (int): Valor umbral para detectar oscuridad (0-4095, default: 1500)
            muestras (int): Numero de muestras para promediar (default: 5)
        """
        self.adc = ADC(Pin(pin_num))
        # Configurar atenuacion para leer rango completo 0-3.3V
        self.adc.atten(ADC.ATTN_11DB)
        self.adc.width(ADC.WIDTH_12BIT)
        self.umbral_oscuridad = umbral_oscuridad
        self.muestras = muestras
        self.ultima_lectura = None

    def leer(self):
        """
        Lee el valor del sensor LDR.
        Retorna un valor promedio de multiples lecturas para mayor estabilidad.

        Returns:
            int: Valor ADC de 0 a 4095 (mayor valor = mas luz)
        """
        # Promediar multiples lecturas para mayor estabilidad
        suma = sum(self.adc.read() for _ in range(self.muestras))
        self.ultima_lectura = suma // self.muestras
        return self.ultima_lectura

    def leer_voltaje(self):
        """
        Lee el voltaje del sensor LDR en voltios.

        Returns:
            float: Voltaje en voltios (0.0 a 3.3V)
        """
        valor_adc = self.leer()
        return (valor_adc / 4095) * 3.3

    def es_oscuro(self):
        """
        Detecta si hay oscuridad basandose en el umbral configurado.

        Returns:
            bool: True si esta oscuro, False si hay luz
        """
        lectura = self.leer()
        return lectura < self.umbral_oscuridad

    def es_luminoso(self):
        """
        Detecta si hay suficiente luz basandose en el umbral configurado.

        Returns:
            bool: True si hay luz, False si esta oscuro
        """
        return not self.es_oscuro()

    def set_umbral(self, umbral):
        """
        Configura el umbral de oscuridad.

        Args:
            umbral (int): Nuevo valor umbral (0-4095)
        """
        self.umbral_oscuridad = umbral

    def get_ultima_lectura(self):
        """Retorna la ultima lectura realizada."""
        return self.ultima_lectura


class SensorHumedadSuelo:
    """
    Clase para manejar un sensor de humedad del suelo.
    El sensor mide la conductividad del suelo; mayor humedad = menor resistencia = menor voltaje.
    """

    def __init__(self, pin_num, umbral_seco=30, muestras=5):
        """
        Inicializa el sensor de humedad del suelo.

        Args:
            pin_num (int): Numero del pin GPIO ADC donde esta conectado el sensor
            umbral_seco (int): Umbral de humedad en % para considerar seco (default: 30%)
            muestras (int): Numero de muestras para promediar (default: 5)
        """
        self.adc = ADC(Pin(pin_num))
        # Configurar atenuacion para leer rango completo 0-3.3V
        self.adc.atten(ADC.ATTN_11DB)
        self.adc.width(ADC.WIDTH_12BIT)
        self.umbral_seco = umbral_seco
        self.muestras = muestras
        self.ultima_lectura = None
        self.ultima_humedad = None

    def leer(self):
        """
        Lee el valor ADC del sensor de humedad del suelo.
        Retorna un valor promedio de multiples lecturas para mayor estabilidad.

        Returns:
            int: Valor ADC de 0 a 4095 (mayor valor = menos humedad, menor valor = mas humedad)
        """
        # Promediar multiples lecturas para mayor estabilidad
        suma = sum(self.adc.read() for _ in range(self.muestras))
        self.ultima_lectura = suma // self.muestras
        return self.ultima_lectura

    def leer_humedad(self):
        """
        Lee el porcentaje de humedad del suelo.
        La formula convierte el valor ADC a porcentaje:
        - Valor alto (4095) = 0% humedad (suelo seco)
        - Valor bajo (0) = 100% humedad (suelo muy humedo)

        Returns:
            int: Porcentaje de humedad (0-100%)
        """
        valor_adc = self.leer()
        # Convertir ADC a porcentaje de humedad
        # Valor maximo (4095) = 0% humedad, Valor minimo (0) = 100% humedad
        humedad = 100 - int((valor_adc / 4095) * 100)
        self.ultima_humedad = humedad
        return humedad

    def leer_voltaje(self):
        """
        Lee el voltaje del sensor en voltios.

        Returns:
            float: Voltaje en voltios (0.0 a 3.3V)
        """
        valor_adc = self.leer()
        return (valor_adc / 4095) * 3.3

    def esta_seco(self):
        """
        Detecta si el suelo esta seco basandose en el umbral configurado.

        Returns:
            bool: True si el suelo esta seco, False si tiene suficiente humedad
        """
        humedad = self.leer_humedad()
        return humedad < self.umbral_seco

    def necesita_agua(self):
        """
        Detecta si el suelo necesita agua (alias de esta_seco).

        Returns:
            bool: True si necesita agua, False si esta bien
        """
        return self.esta_seco()

    def tiene_suficiente_humedad(self):
        """
        Detecta si el suelo tiene suficiente humedad.

        Returns:
            bool: True si tiene suficiente humedad, False si esta seco
        """
        return not self.esta_seco()

    def get_estado_texto(self):
        """
        Retorna un texto descriptivo del estado del suelo.

        Returns:
            str: "Necesita agua" o "OK"
        """
        if self.necesita_agua():
            return "Necesita agua"
        else:
            return "OK"

    def set_umbral_seco(self, umbral):
        """
        Configura el umbral de humedad para considerar el suelo seco.

        Args:
            umbral (int): Nuevo umbral de humedad en % (0-100)
        """
        self.umbral_seco = umbral

    def get_ultima_lectura(self):
        """Retorna la ultima lectura ADC realizada."""
        return self.ultima_lectura

    def get_ultima_humedad(self):
        """Retorna el ultimo porcentaje de humedad calculado."""
        return self.ultima_humedad


class PIRSensor:
    """
    Clase para manejar el sensor PIR HC-SR501 (sensor de movimiento).
    El sensor entrega senal digital HIGH cuando detecta movimiento.
    """

    def __init__(self, pin_num):
        """
        Inicializa el sensor PIR.

        Args:
            pin_num (int): Numero del pin GPIO donde esta conectado el sensor PIR
        """
        self.pin = Pin(pin_num, Pin.IN)
        self.ultima_deteccion = False

    def detectar_movimiento(self):
        """
        Lee el estado del sensor PIR.

        Returns:
            bool: True si detecta movimiento, False si no hay movimiento
        """
        self.ultima_deteccion = self.pin.value() == 1
        return self.ultima_deteccion

    def hay_movimiento(self):
        """
        Metodo alternativo para detectar movimiento (alias de detectar_movimiento).

        Returns:
            bool: True si detecta movimiento, False si no hay movimiento
        """
        return self.detectar_movimiento()

    def get_ultima_deteccion(self):
        """Retorna el estado de la ultima deteccion."""
        return self.ultima_deteccion


class MQ2SensorDigital:
    """
    Clase para manejar el sensor de gas MQ-2 en modo salida digital.
    Detecta gases inflamables y humo; la salida digital se activa (HIGH) al superar el umbral.
    """

    def __init__(self, pin_num):
        """
        Inicializa el sensor MQ-2.

        Args:
            pin_num (int): Numero del pin GPIO donde esta conectada la salida digital del MQ-2
        """
        self.pin = Pin(pin_num, Pin.IN)
        self.detectado = False

    def hay_gas(self):
        """
        Detecta si el MQ-2 activo su salida digital.
        Nota: La mayoria de modulos MQ-2 tienen salida invertida (LOW cuando detecta gas).

        Returns:
            bool: True si se detecta gas/humo (pin LOW), False en caso contrario.
        """
        self.detectado = self.pin.value() == 0  # Invertido: LOW = gas detectado
        return self.detectado

    def get_estado(self):
        """Retorna el ultimo estado leido del sensor."""
        return self.detectado


class ControlLuz:
    """
    Clase para controlar una luz (LED o rele) en casa domotica.
    """

    def __init__(self, pin_num):
        """
        Inicializa el control de luz.

        Args:
            pin_num (int): Numero del pin GPIO donde esta conectada la luz
        """
        self.pin = Pin(pin_num, Pin.OUT)
        self.estado = False
        self.apagar()

    def encender(self):
        """Enciende la luz."""
        self.pin.on()
        self.estado = True

    def apagar(self):
        """Apaga la luz."""
        self.pin.off()
        self.estado = False

    def toggle(self):
        """Alterna el estado de la luz (encendido/apagado)."""
        if self.estado:
            self.apagar()
        else:
            self.encender()

    def get_estado(self):
        """Retorna el estado actual de la luz."""
        return self.estado


class MotorDC:
    """
    Clase para controlar un motor DC con velocidad fija y un solo sentido.
    Incluye proteccion de voltaje para evitar danos al motor.
    """

    def __init__(self, pin_num, voltaje_max_motor=6.0, voltaje_alimentacion=9.0,
                 velocidad_duty=1023, frecuencia=10000):
        """
        Inicializa el motor DC.

        Args:
            pin_num (int): Pin GPIO para PWM del motor
            voltaje_max_motor (float): Voltaje maximo del motor en voltios (default: 6.0V)
            voltaje_alimentacion (float): Voltaje de alimentacion en voltios (default: 9.0V)
            velocidad_duty (int): Duty cycle para velocidad (0-1023, default: 1023 = maxima)
            frecuencia (int): Frecuencia PWM en Hz (default: 10000 = 10kHz)
        """
        self.pwm = PWM(Pin(pin_num), frecuencia)
        self.voltaje_max_motor = voltaje_max_motor
        self.voltaje_alimentacion = voltaje_alimentacion
        self.frecuencia = frecuencia

        # Calcular duty maximo protegido para evitar sobrevoltaje
        factor_limite = voltaje_max_motor / voltaje_alimentacion
        self.duty_maximo_protegido = int(1023 * factor_limite)

        # Configurar velocidad inicial
        self.set_velocidad(velocidad_duty)
        self.estado = False
        self.apagar()

    def set_velocidad(self, duty):
        """
        Configura la velocidad del motor.

        Args:
            duty (int): Duty cycle 0-1023 (1023 = maxima velocidad)
        """
        # Limitar duty cycle para proteger motor
        if duty > self.duty_maximo_protegido:
            self.velocidad_duty = self.duty_maximo_protegido
        elif duty < 0:
            self.velocidad_duty = 0
        else:
            self.velocidad_duty = duty

    def set_voltaje_max(self, voltaje_max):
        """
        Configura el voltaje maximo del motor y recalcula proteccion.

        Args:
            voltaje_max (float): Nuevo voltaje maximo en voltios
        """
        self.voltaje_max_motor = voltaje_max
        factor_limite = voltaje_max / self.voltaje_alimentacion
        self.duty_maximo_protegido = int(1023 * factor_limite)
        # Ajustar velocidad actual si es necesario
        if self.velocidad_duty > self.duty_maximo_protegido:
            self.velocidad_duty = self.duty_maximo_protegido

    def encender(self):
        """Enciende el motor con velocidad configurada."""
        self.pwm.duty(self.velocidad_duty)
        self.estado = True

    def apagar(self):
        """Apaga el motor."""
        self.pwm.duty(0)
        self.estado = False

    def get_estado(self):
        """Retorna el estado del motor (True = encendido, False = apagado)."""
        return self.estado

    def get_velocidad(self):
        """Retorna el duty cycle actual de velocidad."""
        return self.velocidad_duty


class BuzzerActivo:
    """
    Clase para manejar un buzzer activo (zumbador TMB12A05).
    Un buzzer activo tiene oscilador interno, solo necesita senal digital HIGH/LOW.
    Permite generar diferentes tipos de alertas y sonidos.
    """

    def __init__(self, pin_num):
        """
        Inicializa el buzzer activo.

        Args:
            pin_num (int): Numero del pin GPIO donde esta conectado el buzzer
        """
        self.pin = Pin(pin_num, Pin.OUT)
        self.apagar()

    def encender(self):
        """Enciende el buzzer (pone el pin en HIGH/3.3V)."""
        self.pin.on()

    def apagar(self):
        """Apaga el buzzer (pone el pin en LOW/0V)."""
        self.pin.off()

    def beep(self, duracion_ms=200):
        """
        Genera un beep simple.

        Args:
            duracion_ms (int): Duracion del beep en milisegundos (default: 200ms)
        """
        self.encender()
        sleep_ms(duracion_ms)
        self.apagar()

    def beep_doble(self, duracion_ms=150, pausa_ms=100):
        """
        Genera dos beeps consecutivos.

        Args:
            duracion_ms (int): Duracion de cada beep en ms (default: 150ms)
            pausa_ms (int): Pausa entre beeps en ms (default: 100ms)
        """
        self.beep(duracion_ms)
        sleep_ms(pausa_ms)
        self.beep(duracion_ms)

    def beep_triple(self, duracion_ms=100, pausa_ms=80):
        """
        Genera tres beeps consecutivos.

        Args:
            duracion_ms (int): Duracion de cada beep en ms (default: 100ms)
            pausa_ms (int): Pausa entre beeps en ms (default: 80ms)
        """
        for _ in range(3):
            self.beep(duracion_ms)
            sleep_ms(pausa_ms)

    def alarma(self, ciclos=3, duracion_on=200, duracion_off=200):
        """
        Genera un patron de alarma (sonido intermitente).

        Args:
            ciclos (int): Numero de ciclos on/off (default: 3)
            duracion_on (int): Duracion encendido en ms (default: 200ms)
            duracion_off (int): Duracion apagado en ms (default: 200ms)
        """
        for _ in range(ciclos):
            self.encender()
            sleep_ms(duracion_on)
            self.apagar()
            sleep_ms(duracion_off)

    def error(self):
        """Genera un sonido de error (beep largo)."""
        self.beep(duracion_ms=500)

    def exito(self):
        """Genera un sonido de exito (beep doble corto)."""
        self.beep_doble(duracion_ms=100, pausa_ms=50)

    def advertencia(self):
        """Genera un sonido de advertencia (beep triple)."""
        self.beep_triple(duracion_ms=150, pausa_ms=100)


def leer_voltaje_promedio(sensor, muestras=10, fc=(3.3 / 4095)):
    return sum(sensor.read() for _ in range(muestras)) / muestras * fc


def marco(oled):
    oled.line(0, 63, 127, 63, 1)
    oled.line(0, 0, 127, 0, 1)
    oled.line(0, 0, 0, 127, 1)
    oled.line(127, 0, 127, 63, 1)


def Test():
    # Usar diferentes alertas
    buzzer.exito()  # Sonido de exito
    # buzzer.error()  # Sonido de error
    # buzzer.advertencia()  # Sonido de advertencia
    # buzzer.alarma(ciclos=5)


if __name__ == "__main__":
    WIDTH = 128
    HEIGHT = 64

    # pot = ADC(32)
    # pot.atten(ADC.ATTN_11DB)
    # pot.width(ADC.WIDTH_12BIT)
    # FACTOR = 3.3 / 4095

    # Inicializar I2C para OLED
    i2c = I2C(scl=Pin(23), sda=Pin(22))
    oled = SSD1306_I2C(WIDTH, HEIGHT, i2c)

    # Inicializar sensor DHT11 (GPIO 4 - ESP32 DevKitC)
    sensor_dht = DHT11Sensor(pin_num=4, tiempo_min_lectura=2000)

    # Inicializar sensor LDR (GPIO 34 - ESP32 DevKitC, solo entrada ADC)
    sensor_ldr = LDRSensor(pin_num=34, umbral_oscuridad=1500, muestras=5)

    # Inicializar control de luz (GPIO 2 - ESP32 DevKitC)
    luz = ControlLuz(pin_num=2)

    # Inicializar buzzer activo (GPIO 18 - ESP32 DevKitC)
    buzzer = BuzzerActivo(pin_num=18)

    # Inicializar motor DC (GPIO 19 - ESP32 DevKitC)
    # Configuracion: motor 6V maximo, alimentacion 9V, velocidad maxima por defecto
    motor = MotorDC(pin_num=19, voltaje_max_motor=6.0, voltaje_alimentacion=9.0,
                    velocidad_duty=1023, frecuencia=10000)

    # Inicializar sensor PIR HC-SR501 (GPIO 5 - ESP32 DevKitC)
    sensor_pir = PIRSensor(pin_num=5)

    # Inicializar control de luces para PIR (GPIO 21 - ESP32 DevKitC, transistor 2N2222)
    luces_pir = ControlLuz(pin_num=21)

    # Inicializar sensor de gas MQ-2 (salida digital en GPIO 27)
    sensor_gas = MQ2SensorDigital(pin_num=27)

    # Inicializar sensor de humedad del suelo (GPIO 32 - ESP32 DevKitC, solo entrada ADC)
    sensor_humedad_suelo = SensorHumedadSuelo(pin_num=32, umbral_seco=30, muestras=5)

    buffer = bytearray(iron)
    fb = framebuf.FrameBuffer(buffer, WIDTH, HEIGHT, framebuf.MONO_HLSB)

    # Global Variables
    t = 0
    y = [55, 55]
    x = [25, 25]

    # Image
    oled.fill(0)
    oled.blit(fb, 0, 0)
    for i in range(6):
        oled.invert(i % 2 == 0)
        sleep_ms(1000)
        oled.show()
    oled.fill(0)

    buzzer.beep()  # Beep simple
    while True:
        # Leer datos del sensor DHT11
        temperatura, humedad = sensor_dht.leer()

        # Si no hay datos validos, mostrar valores por defecto o mensaje de error
        if temperatura is None or humedad is None:
            temperatura = 0
            humedad = 0

        # Activar motor si la temperatura supera 35 degC
        if temperatura > 25:
            motor.encender()  # Encender motor cuando temperatura alta
        else:
            motor.apagar()  # Apagar motor cuando temperatura normal

        # Control automatico de luz basado en LDR
        valor_ldr = sensor_ldr.leer()
        if sensor_ldr.es_oscuro():
            luz.encender()  # Encender luz cuando esta oscuro
            estado_luz = "ON"
        else:
            luz.apagar()  # Apagar luz cuando hay suficiente luz
            estado_luz = "OFF"

        # Control automatico de luces basado en PIR (deteccion de movimiento)
        if sensor_pir.detectar_movimiento():
            luces_pir.encender()  # Encender luces cuando detecta movimiento
            estado_pir = "MOV"
        else:
            luces_pir.apagar()  # Apagar luces cuando no hay movimiento
            estado_pir = "---"

        # Deteccion de gas MQ-2 (salida digital)
        if sensor_gas.hay_gas():
            buzzer.advertencia()  # Alarma sonora de advertencia
            estado_gas = "GAS"
        else:
            estado_gas = "---"

        # Leer humedad del suelo
        humedad_suelo = sensor_humedad_suelo.leer_humedad()
        estado_suelo = sensor_humedad_suelo.get_estado_texto()

        # Estado del motor
        estado_motor = "ON" if motor.get_estado() else "OFF"

        oled.fill(0)
        # marco(oled)
        oled.text(f"Tem:{int(temperatura)}C|Hum:{int(humedad)}%", 3, 3)
        oled.text(f"Luz:{estado_luz}|LDR:{valor_ldr}", 3, 16)
        oled.text(f"PIR:{estado_pir}|Motor:{estado_motor}", 3, 29)
        oled.text(f"MQ2:{estado_gas}", 3, 42)
        oled.text(f"Suelo:{humedad_suelo}%|{estado_suelo}", 3, 55)
        oled.show()
        sleep_ms(1000)
