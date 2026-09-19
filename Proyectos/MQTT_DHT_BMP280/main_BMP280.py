from machine import I2C, Pin
from bme280_float import BME280
from time import sleep

# Configurar I2C
i2c = I2C(1, scl=Pin(22), sda=Pin(21), freq=400000)

# Inicializar sensor
# Si tu sensor tiene direccion 0x77 en lugar de 0x76:
# bme = BME280(i2c=i2c, address=0x77)
bme = BME280(i2c=i2c)

# Configurar presion al nivel del mar para calculo de altitud (en Pa)
# 101325 Pa es el valor estandar, pero puedes ajustarlo a tu ubicacion
bme.sealevel = 101325

print("Iniciando lecturas del BME280...")
print("=" * 50)

while True:
    # Leer datos compensados
    temp, pres, hum = bme.read_compensated_data()

    # Mostrar lecturas
    print(f"\nTemperatura: {temp:.2f} C")
    print(f"Presion:     {pres:.2f} Pa ({pres/100:.2f} hPa)")
    print(f"Humedad:     {hum:.2f} %")

    # Calcular y mostrar altitud
    alt = bme.altitude
    print(f"Altitud:     {alt:.2f} m")

    sleep(3)