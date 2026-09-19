"""
ESP32-WROOM-32 (ESP32S-V1.1) - Script de Diagnostico Completo Unificado

Este script realiza un diagnostico completo del hardware ESP32, probando:
- Informacion del sistema y sensores internos
- GPIO digitales (salida y entrada)
- ADC (entrada analogica)
- DAC (salida analogica)
- PWM
- Touch sensors
- I2C
- SPI
- UART
- Timer
- RTC (Reloj en tiempo real)
- Memoria Flash y RAM

Nota: Los tests de GPIO prueban la logica interna del hardware,
no la conexion fisica externa de los pines.
"""

import machine
import time
import esp
import esp32
import gc
import os
from machine import Pin, ADC, DAC, PWM, TouchPad, Timer, I2C, SPI, UART, RTC

# ============= CONFIGURACION DE TESTS OPCIONALES =============
# Estos valores solo se usan como predeterminado si no se elige por consola
EJECUTAR_TEST_WIFI = False      # Valor por defecto para test de WiFi
EJECUTAR_TEST_BLUETOOTH = False  # Valor por defecto para test de Bluetooth

# Importar modulos opcionales de forma segura (siempre intentar importar)
TestWiFiSeguro = None
TestBluetoothSeguro = None

try:
    from test_wifi import TestWiFiSeguro
except ImportError:
    # Modulo no disponible - esto es normal si no se necesita
    TestWiFiSeguro = None

try:
    from test_bluetooth import TestBluetoothSeguro
except ImportError:
    # Modulo no disponible - esto es normal si no se necesita
    TestBluetoothSeguro = None

# ============= CLASE PRINCIPAL DE DIAGNOSTICO =============
class ESP32Diagnostico:
    def __init__(self, ejecutar_wifi=None, ejecutar_bluetooth=None):
        """
        Inicializa el diagnostico del ESP32

        Args:
            ejecutar_wifi: Si True, ejecuta tests de WiFi (None usa configuracion global)
            ejecutar_bluetooth: Si True, ejecuta tests de Bluetooth (None usa configuracion global)
        """
        self.resultados = {}
        self.errores = []

        # Usar parametros si se proporcionan, sino usar configuracion global
        self.ejecutar_wifi = ejecutar_wifi if ejecutar_wifi is not None else EJECUTAR_TEST_WIFI
        self.ejecutar_bluetooth = ejecutar_bluetooth if ejecutar_bluetooth is not None else EJECUTAR_TEST_BLUETOOTH

        # Verificar disponibilidad de modulos opcionales
        self.wifi_disponible = TestWiFiSeguro is not None and self.ejecutar_wifi
        self.bluetooth_disponible = TestBluetoothSeguro is not None and self.ejecutar_bluetooth

    def print_header(self, titulo):
        print("\n" + "="*50)
        print(f"  {titulo}")
        print("="*50)

    def print_resultado(self, test, estado, detalles=""):
        simbolo = "[OK]" if estado else "[X]"
        status = "OK" if estado else "FALLO"
        print(f"{simbolo} {test}: {status} {detalles}")
        self.resultados[test] = estado
        if not estado:
            self.errores.append(f"{test}: {detalles}")

    # ============= TEST 1: INFORMACION DEL SISTEMA =============
    def test_info_sistema(self):
        self.print_header("INFORMACION DEL SISTEMA")
        try:
            freq_hz = machine.freq()
            freq_mhz = freq_hz / 1000000
            flash_size_bytes = esp.flash_size()
            flash_size_mb = flash_size_bytes / (1024 * 1024)

            print(f"Frecuencia CPU: {freq_hz} Hz ({freq_mhz:.0f} MHz)")
            print(f"Flash size: {flash_size_bytes} bytes ({flash_size_mb:.2f} MB)")
            print(f"ID unico: {machine.unique_id().hex()}")
            print(f"Memoria libre: {gc.mem_free()} bytes")
            print(f"Memoria total: {gc.mem_alloc() + gc.mem_free()} bytes")

            # Temperatura interna (algunos firmwares devuelven Fahrenheit)
            try:
                temp_raw = esp32.raw_temperature()
                temp_c = (temp_raw - 32) * 5/9
                print(f"Temperatura interna: {temp_c:.1f} degC (raw: {temp_raw})")
            except Exception as e:
                print(f"Temperatura interna: No disponible - {e}")

            # Intentar leer sensor Hall (puede no estar disponible en todas las versiones)
            try:
                hall_value = esp32.hall_sensor()
                print(f"Sensor Hall: {hall_value}")
            except AttributeError:
                print("Sensor Hall: No disponible en esta version de MicroPython")
            except Exception as e:
                print(f"Sensor Hall: Error - {e}")

            self.print_resultado("Info Sistema", True)
            return True
        except Exception as e:
            self.print_resultado("Info Sistema", False, str(e))
            return False

    # ============= TEST 2: GPIO DIGITALES =============
    def test_gpio_digital(self):
        self.print_header("TEST GPIO DIGITALES")
        print("Nota: Se prueba la logica interna, no la conexion fisica externa.")

        # Pines GPIO disponibles como salida (excluyendo los de solo entrada y strapping pins)
        pines_gpio = [2, 4, 5, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23,
                      25, 26, 27, 32, 33]

        # Pines de solo entrada (input only)
        pines_solo_entrada = [34, 35, 36, 39]

        fallos = 0
        for pin_num in pines_gpio:
            try:
                # Test como salida
                pin = Pin(pin_num, Pin.OUT)
                pin.value(1)
                time.sleep_ms(10)
                val_high = pin.value()
                pin.value(0)
                time.sleep_ms(10)
                val_low = pin.value()

                # Test como entrada con pull-up
                pin = Pin(pin_num, Pin.IN, Pin.PULL_UP)
                val_up = pin.value()

                # Test como entrada con pull-down
                pin = Pin(pin_num, Pin.IN, Pin.PULL_DOWN)
                val_down = pin.value()

                # Dejar pin en estado seguro (input)
                pin = Pin(pin_num, Pin.IN)

                if val_high == 1 and val_low == 0 and val_up == 1 and val_down == 0:
                    print(f"  GPIO {pin_num:2d}: OK")
                else:
                    print(f"  GPIO {pin_num:2d}: ADVERTENCIA (OUT: H={val_high} L={val_low}, IN: PU={val_up} PD={val_down})")

            except Exception as e:
                print(f"  GPIO {pin_num:2d}: ERROR - {e}")
                fallos += 1

        # Test pines de solo entrada
        for pin_num in pines_solo_entrada:
            try:
                pin = Pin(pin_num, Pin.IN)
                val = pin.value()
                print(f"  GPIO {pin_num:2d}: OK (Input only - Valor: {val})")
            except Exception as e:
                print(f"  GPIO {pin_num:2d}: ERROR - {e}")
                fallos += 1

        exito = fallos == 0
        total_pines = len(pines_gpio) + len(pines_solo_entrada)
        self.print_resultado("GPIO Digital", exito, f"Probados: {total_pines}, Fallos: {fallos}")
        return exito

    # ============= TEST 3: ADC (ENTRADA ANALOGICA) =============
    def test_adc(self):
        self.print_header("TEST ADC (ANALOG INPUT)")

        # ADC1: Pines 32-39 (GPIO 32, 33, 34, 35, 36, 37, 38, 39)
        # ADC2: No se puede usar cuando WiFi esta activo
        pines_adc = [
            (32, 1, 4),  # GPIO 32 = ADC1_CH4
            (33, 1, 5),  # GPIO 33 = ADC1_CH5
            (34, 1, 6),  # GPIO 34 = ADC1_CH6
            (35, 1, 7),  # GPIO 35 = ADC1_CH7
            (36, 1, 0),  # GPIO 36 = ADC1_CH0 (VP)
            (39, 1, 3),  # GPIO 39 = ADC1_CH3 (VN)
        ]

        fallos = 0
        for gpio, adc_num, canal in pines_adc:
            try:
                adc = ADC(Pin(gpio))
                adc.atten(ADC.ATTN_11DB)  # Rango 0-3.3V
                adc.width(ADC.WIDTH_12BIT)  # Resolucion 12 bits

                # Tomar varias lecturas para mayor precision
                lecturas = [adc.read() for _ in range(10)]
                promedio = sum(lecturas) / len(lecturas)
                voltaje = (promedio / 4095) * 3.3

                print(f"  ADC{adc_num}_CH{canal} (GPIO{gpio}): {promedio:.0f} ({voltaje:.2f}V)")

            except Exception as e:
                print(f"  ADC GPIO{gpio}: ERROR - {e}")
                fallos += 1

        exito = fallos == 0
        self.print_resultado("ADC", exito, f"Probados: {len(pines_adc)}, Fallos: {fallos}")
        return exito

    # ============= TEST 4: DAC (SALIDA ANALOGICA) =============
    def test_dac(self):
        self.print_header("TEST DAC (ANALOG OUTPUT)")

        # DAC: GPIO 25 y GPIO 26
        pines_dac = [25, 26]
        fallos = 0

        for gpio in pines_dac:
            try:
                dac = DAC(Pin(gpio))

                # Probar diferentes valores
                valores = [0, 64, 128, 192, 255]
                print(f"  DAC GPIO{gpio}: ", end="")
                for val in valores:
                    dac.write(val)
                    time.sleep_ms(10)
                    print(f"{val} ", end="")
                print("OK")

                dac.write(0)  # Resetear a 0

            except Exception as e:
                print(f"  DAC GPIO{gpio}: ERROR - {e}")
                fallos += 1

        exito = fallos == 0
        self.print_resultado("DAC", exito, f"Probados: {len(pines_dac)}, Fallos: {fallos}")
        return exito

    # ============= TEST 5: PWM =============
    def test_pwm(self):
        self.print_header("TEST PWM")

        # Probar PWM en varios pines
        pines_pwm = [2, 4, 5, 16, 17, 18, 19]
        fallos = 0

        for gpio in pines_pwm:
            try:
                pwm = PWM(Pin(gpio), freq=1000, duty=512)
                time.sleep_ms(50)

                # Cambiar duty cycle para probar diferentes valores
                for duty in [0, 256, 512, 768, 1023]:
                    pwm.duty(duty)
                    time.sleep_ms(10)

                pwm.deinit()
                print(f"  PWM GPIO{gpio}: OK")

            except Exception as e:
                print(f"  PWM GPIO{gpio}: ERROR - {e}")
                fallos += 1

        exito = fallos == 0
        self.print_resultado("PWM", exito, f"Probados: {len(pines_pwm)}, Fallos: {fallos}")
        return exito

    # ============= TEST 6: TOUCH SENSOR =============
    def test_touch(self):
        self.print_header("TEST TOUCH SENSOR")
        print("Nota: GPIO 0 y 2 pueden fallar (normal - pins de bootstrap/LED)")

        # Touch Pads disponibles
        touch_pines = [
            (4, 0), (0, 1), (2, 2), (15, 3), (13, 4),
            (12, 5), (14, 6), (27, 7), (33, 8), (32, 9)
        ]

        fallos = 0
        for gpio, touch_num in touch_pines:
            try:
                touch = TouchPad(Pin(gpio))
                valor = touch.read()
                print(f"  Touch{touch_num} (GPIO{gpio}): {valor}")

            except Exception as e:
                print(f"  Touch GPIO{gpio}: ERROR - {e}")
                # No contamos como fallo los GPIO 0 y 2 que es normal
                if gpio not in [0, 2]:
                    fallos += 1

        exito = fallos == 0
        self.print_resultado("Touch Sensor", exito, f"Probados: {len(touch_pines)}, Fallos: {fallos}")
        return exito

    # ============= TEST 7: I2C =============
    def test_i2c(self):
        self.print_header("TEST I2C")

        configuraciones = [
            (22, 21, 0),  # SCL=22, SDA=21, bus 0
            (25, 26, 1),  # SCL=25, SDA=26, bus 1 (alternativo)
        ]

        fallos = 0
        for scl, sda, bus in configuraciones:
            try:
                i2c = I2C(bus, scl=Pin(scl), sda=Pin(sda), freq=100000)
                dispositivos = i2c.scan()
                print(f"  I2C{bus} (SCL={scl}, SDA={sda}): {len(dispositivos)} dispositivos encontrados")
                if dispositivos:
                    print(f"    Direcciones: {[hex(d) for d in dispositivos]}")
                # I2C no tiene metodo deinit() en MicroPython ESP32
                # El objeto se limpia automaticamente al salir del scope

            except Exception as e:
                print(f"  I2C{bus}: ERROR - {e}")
                fallos += 1

        exito = fallos == 0
        self.print_resultado("I2C", exito, f"Buses probados: {len(configuraciones)}")
        return exito

    # ============= TEST 8: SPI =============
    def test_spi(self):
        self.print_header("TEST SPI")

        configuraciones = [
            (1, 18, 19, 23),  # HSPI: bus 1, SCK=18, MISO=19, MOSI=23
            (2, 14, 12, 13),  # VSPI: bus 2, SCK=14, MISO=12, MOSI=13
        ]

        fallos = 0
        for bus, sck, miso, mosi in configuraciones:
            try:
                spi = SPI(bus, baudrate=1000000, polarity=0, phase=0,
                         sck=Pin(sck), miso=Pin(miso), mosi=Pin(mosi))

                # Test de escritura/lectura
                data_out = bytes([0x55, 0xAA, 0xFF, 0x00])
                data_in = bytearray(4)
                spi.write_readinto(data_out, data_in)

                print(f"  SPI{bus} (SCK={sck}, MISO={miso}, MOSI={mosi}): OK")
                print(f"    Enviado: {[hex(b) for b in data_out]}")
                print(f"    Recibido: {[hex(b) for b in data_in]}")

                spi.deinit()

            except Exception as e:
                print(f"  SPI{bus}: ERROR - {e}")
                fallos += 1

        exito = fallos == 0
        self.print_resultado("SPI", exito, f"Buses probados: {len(configuraciones)}")
        return exito

    # ============= TEST 9: UART =============
    def test_uart(self):
        self.print_header("TEST UART")

        configuraciones = [
            (1, 16, 17),  # UART1: TX=16, RX=17
            (2, 4, 5),    # UART2: TX=4, RX=5
        ]

        fallos = 0
        for uart_num, tx, rx in configuraciones:
            try:
                uart = UART(uart_num, baudrate=115200, tx=tx, rx=rx)
                uart.init(115200, bits=8, parity=None, stop=1)

                # Test de escritura
                mensaje = b"TEST_ESP32"
                uart.write(mensaje)
                time.sleep_ms(100)

                # Intentar leer (en loopback no funcionara sin conexion fisica)
                if uart.any():
                    recibido = uart.read()
                    print(f"  UART{uart_num} (TX={tx}, RX={rx}): OK - Recibido: {recibido}")
                else:
                    print(f"  UART{uart_num} (TX={tx}, RX={rx}): OK - Sin loopback")

                uart.deinit()

            except Exception as e:
                print(f"  UART{uart_num}: ERROR - {e}")
                fallos += 1

        exito = fallos == 0
        self.print_resultado("UART", exito, f"Puertos probados: {len(configuraciones)}")
        return exito

    # ============= TEST 10: TIMER =============
    def test_timer(self):
        self.print_header("TEST TIMER")

        try:
            timer_ok = False
            def timer_callback(t):
                nonlocal timer_ok
                timer_ok = True

            tim = Timer(0)
            tim.init(period=500, mode=Timer.PERIODIC, callback=timer_callback)
            time.sleep_ms(600)  # Esperar un poco mas de un periodo

            tim.deinit()
            time.sleep_ms(100)

            if timer_ok:
                print("  Timer: OK - Callback ejecutado correctamente")
                self.print_resultado("Timer", True)
                return True
            else:
                print("  Timer: ADVERTENCIA - Callback no ejecutado")
                self.print_resultado("Timer", False, "Callback no ejecutado")
                return False

        except Exception as e:
            self.print_resultado("Timer", False, str(e))
            return False

    # ============= TEST 11: RTC (RELOJ) =============
    def test_rtc(self):
        self.print_header("TEST RTC (Real Time Clock)")

        try:
            rtc = RTC()

            # Configurar fecha/hora de prueba
            rtc.datetime((2024, 12, 16, 1, 10, 30, 0, 0))  # ano, mes, dia, dia_semana, hora, min, seg, subseg
            time.sleep_ms(100)

            # Leer fecha/hora
            fecha_hora = rtc.datetime()
            print(f"  Fecha/Hora configurada: {fecha_hora[0]}-{fecha_hora[1]:02d}-{fecha_hora[2]:02d} " +
                  f"{fecha_hora[4]:02d}:{fecha_hora[5]:02d}:{fecha_hora[6]:02d}")

            self.print_resultado("RTC", True)
            return True

        except Exception as e:
            self.print_resultado("RTC", False, str(e))
            return False

    # ============= TEST 12: MEMORIA FLASH =============
    def test_memoria(self):
        self.print_header("TEST MEMORIA FLASH Y RAM")

        try:
            # Informacion de memoria RAM
            gc.collect()
            ram_libre = gc.mem_free()
            ram_total = gc.mem_alloc() + gc.mem_free()

            # Informacion de memoria Flash
            stat = os.statvfs('/')
            block_size = stat[0]
            total_blocks = stat[2]
            free_blocks = stat[3]

            total_mb = (total_blocks * block_size) / (1024 * 1024)
            libre_mb = (free_blocks * block_size) / (1024 * 1024)
            usado_mb = total_mb - libre_mb

            print(f"  RAM Total: {ram_total / 1024:.2f} KB")
            print(f"  RAM Libre: {ram_libre / 1024:.2f} KB")
            print(f"  Flash Total: {total_mb:.2f} MB")
            print(f"  Flash Usado: {usado_mb:.2f} MB")
            print(f"  Flash Libre: {libre_mb:.2f} MB")

            # Test de escritura/lectura en Flash
            test_file = 'test_diagnostic.txt'
            test_data = "ESP32 Diagnostic Test OK"

            with open(test_file, 'w') as f:
                f.write(test_data)

            with open(test_file, 'r') as f:
                read_data = f.read()

            os.remove(test_file)

            if read_data == test_data:
                print("  Escritura/Lectura Flash: OK")
                self.print_resultado("Memoria", True, "Lectura/Escritura OK")
                return True
            else:
                self.print_resultado("Memoria", False, "Error en lectura/escritura")
                return False

        except Exception as e:
            self.print_resultado("Memoria", False, str(e))
            return False

    # ============= EJECUTAR TODOS LOS TESTS =============
    def ejecutar_todos(self):
        print("\n")
        print("="*62)
        print(" " * 15 + "ESP32 DIAGNOSTICO COMPLETO" + " " * 19)
        print("="*62)

        # Mostrar configuracion de tests opcionales
        if self.ejecutar_wifi or self.ejecutar_bluetooth:
            print("\nTests opcionales:")
            if self.ejecutar_wifi:
                estado_wifi = "Habilitado" if self.wifi_disponible else "No disponible"
                print(f"  WiFi: {estado_wifi}")
            if self.ejecutar_bluetooth:
                estado_bt = "Habilitado" if self.bluetooth_disponible else "No disponible"
                print(f"  Bluetooth: {estado_bt}")
            print()

        inicio = time.ticks_ms()

        # Ejecutar todos los tests basicos
        self.test_info_sistema()
        self.test_gpio_digital()
        self.test_adc()
        self.test_dac()
        self.test_pwm()
        self.test_touch()
        self.test_i2c()
        self.test_spi()
        self.test_uart()
        self.test_timer()
        self.test_rtc()
        self.test_memoria()

        # Ejecutar tests opcionales si estan habilitados
        if self.wifi_disponible:
            try:
                test_wifi = TestWiFiSeguro()
                test_wifi.ejecutar_todos()
                # Combinar resultados (opcional: agregar resultados de WiFi al resumen)
                print(f"\n  [WiFi] Tests completados: {len(test_wifi.resultados)}")
            except Exception as e:
                print(f"  [WiFi] Error ejecutando tests: {e}")

        if self.bluetooth_disponible:
            try:
                test_bluetooth = TestBluetoothSeguro()
                test_bluetooth.ejecutar_todos()
                # Combinar resultados (opcional: agregar resultados de Bluetooth al resumen)
                print(f"\n  [Bluetooth] Tests completados: {len(test_bluetooth.resultados)}")
            except Exception as e:
                print(f"  [Bluetooth] Error ejecutando tests: {e}")

        fin = time.ticks_ms()
        duracion = time.ticks_diff(fin, inicio) / 1000

        # Resumen final (solo tests basicos)
        self.print_header("RESUMEN FINAL - TESTS BASICOS")
        total_tests = len(self.resultados)
        tests_ok = sum(self.resultados.values())
        tests_fallo = total_tests - tests_ok

        print(f"Total de tests basicos: {total_tests}")
        print(f"[OK] Tests OK: {tests_ok}")
        print(f"[X] Tests FALLO: {tests_fallo}")
        print(f"Tiempo total: {duracion:.2f} segundos")
        if total_tests > 0:
            print(f"Tasa de exito: {(tests_ok/total_tests)*100:.1f}%")

        if self.errores:
            print("\nErrores detectados:")
            for error in self.errores:
                print(f"  - {error}")
        else:
            print("\n>>> Todos los tests basicos pasaron exitosamente!")

        print("\n" + "="*60)

def _leer_opcion_si_no(mensaje, por_defecto=False):
    """
    Lee una opcion SI/NO desde consola.

    - 's', 'si', 'si', 'y', 'yes' -> True
    - 'n', 'no' -> False
    - Enter vacio u otra cosa -> por_defecto
    """
    try:
        resp = input(mensaje).strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\nEntrada cancelada, usando valor por defecto.")
        return por_defecto

    if resp in ("s", "si", "si", "y", "yes"):
        return True
    if resp in ("n", "no"):
        return False
    return por_defecto


# ============= EJECUTAR DIAGNOSTICO =============
if __name__ == "__main__":
    print("\nConfiguracion de tests opcionales:")
    ejecutar_wifi = _leer_opcion_si_no(
        "Ejecutar tests de WiFi? [s/N]: ",
        por_defecto=EJECUTAR_TEST_WIFI,
    )
    ejecutar_bluetooth = _leer_opcion_si_no(
        "Ejecutar tests de Bluetooth? [s/N]: ",
        por_defecto=EJECUTAR_TEST_BLUETOOTH,
    )

    diagnostico = ESP32Diagnostico(
        ejecutar_wifi=ejecutar_wifi,
        ejecutar_bluetooth=ejecutar_bluetooth,
    )
    diagnostico.ejecutar_todos()
