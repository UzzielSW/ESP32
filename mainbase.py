"""
MicroPython IoT Weather Station - ESP32 físico
Incluye DHT11 (temperatura y humedad) + BMP280 (presión y altitud)

Para ver los datos:
1. Ve a http://www.hivemq.com/demos/websocket-client/
2. Click "Connect"
3. En Subscriptions, click "Add New Topic Subscription"
4. En el campo Topic, escribe "esp32-weather-brayan" y click "Subscribe"

Ahora deberías ver los mensajes de temperatura, humedad, presión y altitud en tiempo real.
"""

import network
import time
from machine import Pin
import dht
import ujson
from umqtt.simple import MQTTClient
from bmp280_micropython import BMP280

# ==========================
# CONFIGURACIÓN WIFI
# ==========================
WIFI_SSID = "KD"
WIFI_PASSWORD = "g9L311*4"

# ==========================
# PARÁMETROS MQTT (Broker público sin SSL)
# ==========================
MQTT_CLIENT_ID = "esp32-weather-brayan"
MQTT_BROKER    = "broker.mqttdashboard.com"  # Broker público gratuito
MQTT_TOPIC     = "esp32-weather-brayan"

# ==========================
# SENSORES
# ==========================
# DHT11 para temperatura y humedad
dht_sensor = dht.DHT11(Pin(23))

# BMP280 para presión y altitud (I2C: SDA=21, SCL=22)
bmp_sensor = BMP280(sda_pin=21, scl_pin=22)

# ==========================
# CONEXIÓN WIFI (igual que wokwi.py)
# ==========================
print("Conectando a WiFi", end="")
sta_if = network.WLAN(network.STA_IF)
sta_if.active(True)
sta_if.connect(WIFI_SSID, WIFI_PASSWORD)
while not sta_if.isconnected():
    print(".", end="")
    time.sleep(0.1)
print(" Conectado!")

# ==========================
# CONEXIÓN MQTT (sin SSL, broker público)
# ==========================
print("Conectando al servidor MQTT... ", end="")

# Conexión MQTT simple sin SSL (puerto 1883)
client = MQTTClient(
    client_id=MQTT_CLIENT_ID,
    server=MQTT_BROKER,
    port=1883  # Puerto estándar MQTT sin SSL
)
client.connect()
print("Conectado!")

# ==========================
# BUCLE PRINCIPAL (con manejo de errores de sensores)
# ==========================
prev_weather = ""
print("🚀 Iniciando monitoreo de estación meteorológica...")
print("📡 Sensores: DHT11 (temp/humedad) + BMP280 (presión/altitud)")

while True:
    try:
        print("Midiendo condiciones climáticas... ", end="")

        # Leer DHT11 (temperatura y humedad)
        dht_sensor.measure()
        temp_dht = dht_sensor.temperature()
        humidity = dht_sensor.humidity()

        # Leer BMP280 (presión y altitud)
        bmp_data = bmp_sensor.get_all_measurements()
        temp_bmp = bmp_data['temperature']
        pressure = bmp_data['pressure']
        altitude = bmp_data['altitude']

        # Usar temperatura del DHT11 como referencia (más confiable para humedad)
        # y temperatura del BMP280 para cálculos de presión
        message = ujson.dumps({
            "temp_dht": temp_dht,      # Temperatura del DHT11
            "temp_bmp": temp_bmp,      # Temperatura del BMP280
            "humidity": humidity,      # Humedad del DHT11
            "pressure": pressure,      # Presión del BMP280 (hPa)
            "altitude": altitude       # Altitud calculada (metros)
        })

        if message != prev_weather:
            print("Actualizado!")
            print("📊 DHT11 - Temp: {:.1f}°C, Humedad: {:.1f}%".format(temp_dht, humidity))
            print("📊 BMP280 - Temp: {:.1f}°C, Presión: {:.1f} hPa, Altitud: {:.1f}m".format(
                temp_bmp, pressure, altitude))
            print("📤 Reportando al tópico MQTT {}: {}".format(MQTT_TOPIC, message))
            client.publish(MQTT_TOPIC, message)
            prev_weather = message
        else:
            print("Sin cambios")

    except OSError as e:
        print("⚠️ Error del sensor DHT11: {}".format(e))
        print("🔄 Reintentando en 5 segundos...")
        time.sleep(5)
        continue

    except Exception as e:
        print("⚠️ Error inesperado: {}".format(e))
        print("🔄 Reintentando en 3 segundos...")
        time.sleep(3)
        continue

    time.sleep(3)  # Esperar 3 segundos entre lecturas