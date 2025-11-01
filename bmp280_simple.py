"""
Driver BMP280 simplificado para debugging
Versión minimalista para identificar problemas
"""

import time
from machine import I2C, Pin

class BMP280Simple:
    def __init__(self, sda_pin=21, scl_pin=22):
        self.sda_pin = sda_pin
        self.scl_pin = scl_pin
        self.i2c = None
        self.addr = None

    def init_i2c(self):
        """Inicializa I2C con configuración robusta"""
        try:
            print("🔧 Inicializando I2C...")

            # Configuración con pull-up interno
            sda = Pin(self.sda_pin, Pin.IN, Pin.PULL_UP)
            scl = Pin(self.scl_pin, Pin.IN, Pin.PULL_UP)

            # Frecuencia baja para mayor compatibilidad
            self.i2c = I2C(0, sda=sda, scl=scl, freq=50000)
            print("   ✅ I2C inicializado")

            return True

        except Exception as e:
            print(f"   ❌ Error inicializando I2C: {e}")
            return False

    def scan_devices(self):
        """Escanea dispositivos I2C"""
        if not self.i2c:
            return []

        try:
            print("🔍 Escaneando dispositivos I2C...")
            devices = self.i2c.scan()
            print(f"   📍 Dispositivos encontrados: {[hex(d) for d in devices]}")
            return devices
        except Exception as e:
            print(f"   ❌ Error escaneando: {e}")
            return []

    def test_address(self, addr):
        """Prueba una dirección I2C específica"""
        if not self.i2c:
            return False

        try:
            print(f"🔧 Probando dirección 0x{addr:02x}...")

            # Intentar leer CHIP_ID (registro 0xD0)
            chip_id = self.i2c.readfrom_mem(addr, 0xD0, 1)[0]
            print(f"   📋 CHIP_ID: 0x{chip_id:02x}")

            if chip_id == 0x58:
                print(f"   ✅ BMP280 encontrado en 0x{addr:02x}")
                self.addr = addr
                return True
            else:
                print(f"   ❌ No es BMP280 (CHIP_ID: 0x{chip_id:02x}, esperado: 0x58)")
                return False

        except Exception as e:
            print(f"   ❌ Error probando 0x{addr:02x}: {e}")
            return False

    def find_sensor(self):
        """Busca el sensor BMP280"""
        if not self.init_i2c():
            return False

        devices = self.scan_devices()

        if not devices:
            print("❌ No se encontraron dispositivos I2C")
            return False

        # Probar direcciones conocidas del BMP280
        for addr in [0x76, 0x77]:
            if addr in devices:
                if self.test_address(addr):
                    return True

        print("❌ BMP280 no encontrado en direcciones conocidas")
        return False

    def read_temperature(self):
        """Lee temperatura (versión simplificada)"""
        if not self.addr:
            return None

        try:
            # Leer datos de temperatura (3 bytes)
            data = self.i2c.readfrom_mem(self.addr, 0xFA, 3)

            # Convertir a temperatura (versión simplificada)
            raw_temp = (data[0] << 12) | (data[1] << 4) | (data[2] >> 4)

            # Compensación básica (aproximada)
            temp = raw_temp / 16384.0 - 0.5
            temp = temp * 100.0  # Convertir a grados Celsius

            return temp

        except Exception as e:
            print(f"❌ Error leyendo temperatura: {e}")
            return None

    def read_pressure(self):
        """Lee presión (versión simplificada)"""
        if not self.addr:
            return None

        try:
            # Leer datos de presión (3 bytes)
            data = self.i2c.readfrom_mem(self.addr, 0xF7, 3)

            # Convertir a presión (versión simplificada)
            raw_pressure = (data[0] << 12) | (data[1] << 4) | (data[2] >> 4)

            # Compensación básica (aproximada)
            pressure = raw_pressure / 100.0  # Convertir a hPa

            return pressure

        except Exception as e:
            print(f"❌ Error leyendo presión: {e}")
            return None

# Función de prueba
def test_bmp280_simple():
    """Prueba el BMP280 con driver simplificado"""
    print("🧪 PROBANDO BMP280 CON DRIVER SIMPLIFICADO")
    print("=" * 50)

    bmp = BMP280Simple(sda_pin=21, scl_pin=22)

    if bmp.find_sensor():
        print("\n📊 Leyendo mediciones...")

        for i in range(5):
            print(f"\n--- Medición {i+1} ---")

            temp = bmp.read_temperature()
            if temp is not None:
                print(f"🌡️  Temperatura: {temp:.2f}°C")
            else:
                print("❌ Error leyendo temperatura")

            pressure = bmp.read_pressure()
            if pressure is not None:
                print(f"🔽 Presión: {pressure:.2f} hPa")
            else:
                print("❌ Error leyendo presión")

            time.sleep(2)
    else:
        print("\n❌ No se pudo encontrar el sensor BMP280")
        print("🔧 Verifica las conexiones físicas")

# Ejecutar prueba si se llama directamente
if __name__ == "__main__":
    test_bmp280_simple()
