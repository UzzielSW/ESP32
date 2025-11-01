"""
Driver BMP280 para MicroPython - ESP32
Adaptado de la librería original para funcionar con MicroPython
"""

import time
from machine import I2C, Pin

# Direcciones I2C del BMP280
I2C_ADDRESS_GND = 0x76
I2C_ADDRESS_VCC = 0x77
CHIP_ID = 0x58

# Registros del BMP280
REG_CHIP_ID = 0xD0
REG_RESET = 0xE0
REG_STATUS = 0xF3
REG_CTRL_MEAS = 0xF4
REG_CONFIG = 0xF5
REG_DATA = 0xF7
REG_CALIBRATION = 0x88

class BMP280:
    def __init__(self, sda_pin=21, scl_pin=22, i2c_addr=None):
        """
        Inicializa el sensor BMP280

        Args:
            sda_pin: Pin SDA (por defecto GPIO 21)
            scl_pin: Pin SCL (por defecto GPIO 22)
            i2c_addr: Dirección I2C del sensor (0x76 o 0x77). Si es None, se detecta automáticamente
        """
        self.sda_pin = sda_pin
        self.scl_pin = scl_pin
        self.i2c_addr = i2c_addr
        self.i2c = None
        self.calibration = None
        self._is_setup = False

    def _read_byte(self, reg):
        """Lee un byte de un registro"""
        return self.i2c.readfrom_mem(self.i2c_addr, reg, 1)[0]

    def _read_bytes(self, reg, length):
        """Lee múltiples bytes de un registro"""
        return self.i2c.readfrom_mem(self.i2c_addr, reg, length)

    def _write_byte(self, reg, value):
        """Escribe un byte a un registro"""
        self.i2c.writeto_mem(self.i2c_addr, reg, bytes([value]))

    def _read_calibration(self):
        """Lee los datos de calibración del sensor"""
        cal_data = self._read_bytes(REG_CALIBRATION, 24)

        # Convierte los bytes a valores de calibración
        self.calibration = {
            'dig_t1': self._bytes_to_uint16(cal_data[0], cal_data[1]),
            'dig_t2': self._bytes_to_int16(cal_data[2], cal_data[3]),
            'dig_t3': self._bytes_to_int16(cal_data[4], cal_data[5]),
            'dig_p1': self._bytes_to_uint16(cal_data[6], cal_data[7]),
            'dig_p2': self._bytes_to_int16(cal_data[8], cal_data[9]),
            'dig_p3': self._bytes_to_int16(cal_data[10], cal_data[11]),
            'dig_p4': self._bytes_to_int16(cal_data[12], cal_data[13]),
            'dig_p5': self._bytes_to_int16(cal_data[14], cal_data[15]),
            'dig_p6': self._bytes_to_int16(cal_data[16], cal_data[17]),
            'dig_p7': self._bytes_to_int16(cal_data[18], cal_data[19]),
            'dig_p8': self._bytes_to_int16(cal_data[20], cal_data[21]),
            'dig_p9': self._bytes_to_int16(cal_data[22], cal_data[23]),
        }

    def _bytes_to_uint16(self, msb, lsb):
        """Convierte dos bytes a entero sin signo de 16 bits"""
        return (msb << 8) | lsb

    def _bytes_to_int16(self, msb, lsb):
        """Convierte dos bytes a entero con signo de 16 bits"""
        value = (msb << 8) | lsb
        if value > 32767:
            value -= 65536
        return value

    def _init_i2c(self):
        """Inicializa la comunicación I2C"""
        if self.i2c is None:
            self.i2c = I2C(0, sda=Pin(self.sda_pin), scl=Pin(self.scl_pin), freq=100000)

    def _find_sensor(self):
        """Busca el sensor BMP280 en las direcciones I2C conocidas"""
        self._init_i2c()

        # Buscar en ambas direcciones posibles
        for addr in [I2C_ADDRESS_GND, I2C_ADDRESS_VCC]:
            try:
                # Intentar leer el CHIP_ID
                chip_id = self.i2c.readfrom_mem(addr, REG_CHIP_ID, 1)[0]
                if chip_id == CHIP_ID:
                    self.i2c_addr = addr
                    print(f"✅ BMP280 encontrado en dirección 0x{addr:02x}")
                    return True
            except:
                continue

        return False

    def setup(self):
        """Configura el sensor BMP280"""
        if self._is_setup:
            return

        # Inicializar I2C si no está inicializado
        self._init_i2c()

        # Si no se especificó dirección, buscarla automáticamente
        if self.i2c_addr is None:
            if not self._find_sensor():
                raise RuntimeError("BMP280 no encontrado. Verifica las conexiones I2C")
        else:
            # Verificar que el sensor esté presente en la dirección especificada
            try:
                chip_id = self._read_byte(REG_CHIP_ID)
                if chip_id != CHIP_ID:
                    raise RuntimeError(f"BMP280 no encontrado en 0x{self.i2c_addr:02x}. CHIP_ID: 0x{chip_id:02x}, esperado: 0x{CHIP_ID:02x}")
            except Exception as e:
                raise RuntimeError(f"Error comunicándose con BMP280 en 0x{self.i2c_addr:02x}: {e}")

        # Configurar modo normal con oversampling
        # osrs_t = 101 (16x oversampling para temperatura)
        # osrs_p = 101 (16x oversampling para presión)
        # mode = 11 (modo normal)
        ctrl_meas = 0b10110111  # 0xB7
        self._write_byte(REG_CTRL_MEAS, ctrl_meas)

        # Configurar filtro y standby time
        # t_sb = 100 (500ms standby)
        # filter = 010 (filtro IIR con coeficiente 4)
        config = 0b10010000  # 0x90
        self._write_byte(REG_CONFIG, config)

        # Leer datos de calibración
        self._read_calibration()

        self._is_setup = True
        print("✅ BMP280 configurado correctamente")

    def _compensate_temperature(self, raw_temp):
        """Compensa la temperatura usando los datos de calibración"""
        if not self.calibration:
            return 0

        var1 = (raw_temp / 16384.0 - self.calibration['dig_t1'] / 1024.0) * self.calibration['dig_t2']
        var2 = raw_temp / 131072.0 - self.calibration['dig_t1'] / 8192.0
        var2 = var2 * var2 * self.calibration['dig_t3']
        self.t_fine = var1 + var2
        return self.t_fine / 5120.0

    def _compensate_pressure(self, raw_pressure):
        """Compensa la presión usando los datos de calibración"""
        if not self.calibration:
            return 0

        var1 = self.t_fine / 2.0 - 64000.0
        var2 = var1 * var1 * self.calibration['dig_p6'] / 32768.0
        var2 = var2 + var1 * self.calibration['dig_p5'] * 2
        var2 = var2 / 4.0 + self.calibration['dig_p4'] * 65536.0
        var1 = (self.calibration['dig_p3'] * var1 * var1 / 524288.0 + self.calibration['dig_p2'] * var1) / 524288.0
        var1 = (1.0 + var1 / 32768.0) * self.calibration['dig_p1']
        pressure = 1048576.0 - raw_pressure
        pressure = (pressure - var2 / 4096.0) * 6250.0 / var1
        var1 = self.calibration['dig_p9'] * pressure * pressure / 2147483648.0
        var2 = pressure * self.calibration['dig_p8'] / 32768.0
        return pressure + (var1 + var2 + self.calibration['dig_p7']) / 16.0

    def get_temperature(self):
        """Obtiene la temperatura en grados Celsius"""
        self.setup()

        # Leer datos de temperatura y presión (6 bytes)
        data = self._read_bytes(REG_DATA, 6)

        # Extraer temperatura (3 bytes: 0, 1, 2)
        raw_temp = (data[3] << 12) | (data[4] << 4) | (data[5] >> 4)

        # Compensar temperatura
        return self._compensate_temperature(raw_temp)

    def get_pressure(self):
        """Obtiene la presión en hPa"""
        self.setup()

        # Leer datos de temperatura y presión (6 bytes)
        data = self._read_bytes(REG_DATA, 6)

        # Extraer temperatura (3 bytes: 0, 1, 2)
        raw_temp = (data[3] << 12) | (data[4] << 4) | (data[5] >> 4)

        # Extraer presión (3 bytes: 0, 1, 2)
        raw_pressure = (data[0] << 12) | (data[1] << 4) | (data[2] >> 4)

        # Compensar temperatura primero (necesario para presión)
        self._compensate_temperature(raw_temp)

        # Compensar presión
        return self._compensate_pressure(raw_pressure) / 100.0  # Convertir a hPa

    def get_altitude(self, sea_level_pressure=1013.25):
        """
        Calcula la altitud basada en la presión

        Args:
            sea_level_pressure: Presión a nivel del mar en hPa (por defecto 1013.25)

        Returns:
            Altitud en metros
        """
        pressure = self.get_pressure()
        temperature = self.get_temperature()

        # Fórmula barométrica para calcular altitud
        altitude = ((pow((sea_level_pressure / pressure), (1.0 / 5.257)) - 1) * (temperature + 273.15)) / 0.0065
        return altitude

    def get_all_measurements(self, sea_level_pressure=1013.25):
        """
        Obtiene todas las mediciones en una sola llamada

        Returns:
            Diccionario con temperatura, presión y altitud
        """
        temperature = self.get_temperature()
        pressure = self.get_pressure()
        altitude = self.get_altitude(sea_level_pressure)

        return {
            'temperature': temperature,
            'pressure': pressure,
            'altitude': altitude
        }
