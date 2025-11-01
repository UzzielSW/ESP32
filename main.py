import network
import time
import json
from umqtt.simple import MQTTClient
from machine import I2C, Pin
from time import sleep
import dht

# =========================
# CONFIGURACION
# =========================
WIFI_SSID = "KD"
WIFI_PASS = "g9L311*4"
MQTT_SERVER = "mqtt-dashboard.com"
MQTT_PORT = 1883
MQTT_CLIENT_ID = "esp32-weather-brayan"
MQTT_TOPIC = "esp32-weather-brayan"

# =========================
# CONEXION WIFI
# =========================
def wifi_connect():
    print("Activando WiFi...")
    wlan = network.WLAN(network.STA_IF)
    wlan.active(False)
    time.sleep(1)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASS)

    print(f"Conectando a red '{WIFI_SSID}'...")
    t = 0
    while not wlan.isconnected() and t < 30:
        print(".", end="")
        time.sleep(0.5)
        t += 1

    if wlan.isconnected():
        print("\nWiFi conectado correctamente!")
        return True
    else:
        print("\nError: no se pudo conectar al WiFi.")
        return False

# =========================
# CONEXION MQTT
# =========================
def mqtt_connect():
    print("\nIntentando conectar al broker MQTT...")
    try:
        client = MQTTClient(MQTT_CLIENT_ID, MQTT_SERVER, port=MQTT_PORT)
        client.connect()
        print("Conectado exitosamente a", MQTT_SERVER)
        return client
    except Exception as e:
        print("Error al conectar con el broker MQTT:", e)
        return None

# =============================
# CONFIGURACION I2C (BMP280)
# =============================
i2c = I2C(0, scl=Pin(23), sda=Pin(22))
addr = 0x76

def read16_LE(reg):
    data = i2c.readfrom_mem(addr, reg, 2)
    return data[0] | (data[1] << 8)

def readS16_LE(reg):
    val = read16_LE(reg)
    if val > 32767:
        val -= 65536
    return val

def read_calibration_data():
    calib = {}
    calib['T1'] = read16_LE(0x88)
    calib['T2'] = readS16_LE(0x8A)
    calib['T3'] = readS16_LE(0x8C)
    calib['P1'] = read16_LE(0x8E)
    calib['P2'] = readS16_LE(0x90)
    calib['P3'] = readS16_LE(0x92)
    calib['P4'] = readS16_LE(0x94)
    calib['P5'] = readS16_LE(0x96)
    calib['P6'] = readS16_LE(0x98)
    calib['P7'] = readS16_LE(0x9A)
    calib['P8'] = readS16_LE(0x9C)
    calib['P9'] = readS16_LE(0x9E)
    return calib

i2c.writeto_mem(addr, 0xE0, b'\xB6')
sleep(0.2)
i2c.writeto_mem(addr, 0xF4, b'\x27')
i2c.writeto_mem(addr, 0xF5, b'\xA0')
calib = read_calibration_data()

def read_raw_data():
    data = i2c.readfrom_mem(addr, 0xF7, 6)
    adc_p = (data[0] << 12) | (data[1] << 4) | (data[2] >> 4)
    adc_t = (data[3] << 12) | (data[4] << 4) | (data[5] >> 4)
    return adc_t, adc_p

def compensate_temperature(adc_T):
    var1 = (((adc_T / 16384.0) - (calib['T1'] / 1024.0)) * calib['T2'])
    var2 = ((((adc_T / 131072.0) - (calib['T1'] / 8192.0)) ** 2) * calib['T3'])
    t_fine = var1 + var2
    temp = t_fine / 5120.0
    return temp, t_fine

def compensate_pressure(adc_P, t_fine):
    var1 = (t_fine / 2.0) - 64000.0
    var2 = var1 * var1 * (calib['P6'] / 32768.0)
    var2 = var2 + var1 * calib['P5'] * 2.0
    var2 = (var2 / 4.0) + (calib['P4'] * 65536.0)
    var1 = ((calib['P3'] * var1 * var1 / 524288.0) + (calib['P2'] * var1)) / 524288.0
    var1 = (1.0 + var1 / 32768.0) * calib['P1']
    if var1 == 0:
        return 0
    p = 1048576.0 - adc_P
    p = ((p - (var2 / 4096.0)) * 6250.0) / var1
    var1 = calib['P9'] * p * p / 2147483648.0
    var2 = p * calib['P8'] / 32768.0
    p = p + (var1 + var2 + calib['P7']) / 16.0
    return p / 100.0

# =============================
# CONFIGURACION DHT11
# =============================
dht_sensor = dht.DHT11(Pin(21))

# =============================
# CONEXIONES Y LECTURAS
# =============================
if wifi_connect():
    client = mqtt_connect()
    if client:
        while True:
            adc_T, adc_P = read_raw_data()
            temp_bmp, t_fine = compensate_temperature(adc_T)
            pres = compensate_pressure(adc_P, t_fine)
            alt = 44330 * (1 - (pres / 1013.25) ** 0.1903)

            try:
                dht_sensor.measure()
                temp_dht = dht_sensor.temperature()
                hum_dht = dht_sensor.humidity()
            except Exception as e:
                temp_dht = 0
                hum_dht = 0
                print("Error DHT11:", e)

            # Datos en formato JSON
            payload = json.dumps({
                "BMP280": {
                    "temperatura": round(temp_bmp, 2),
                    "presion": round(pres, 2),
                    "altitud": round(alt, 2)
                },
                "DHT11": {
                    "temperatura": round(temp_dht, 2),
                    "humedad": round(hum_dht, 2)
                }
            })

            # Publicar al broker
            print("📤 Publicando datos:", payload)
            client.publish(MQTT_TOPIC, payload)
            sleep(5)
    else:
        print("❌ No se pudo conectar al broker MQTT.")
else:
    print("🚫 No se pudo establecer conexion WiFi.")