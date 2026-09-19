"""
MicroPython IoT Weather Station con DHT11 - ESP32 fisico
Mide temperatura y humedad.

Para ver los datos:
1. Ve a http://www.hivemq.com/demos/websocket-client/
2. Click "Connect"
3. En Subscriptions, click "Add New Topic Subscription"
4. En el campo Topic, escribe "esp32-weather-brayan" y click "Subscribe"

Ahora deberias ver los mensajes de temperatura y humedad en tiempo real.
"""

import network
import time
from machine import Pin
import dht
import ujson
from umqtt.simple import MQTTClient

# ==========================
# CONFIGURACION WIFI
# ==========================
WIFI_SSID = ""
WIFI_PASSWORD = ""

# ==========================
# PARAMETROS MQTT (Broker publico sin SSL)
# ==========================
MQTT_CLIENT_ID = "esp32-weather-brayan"
MQTT_BROKER    = "broker.mqttdashboard.com"  # Broker publico gratuito
MQTT_TOPIC     = "esp32-weather-brayan"

# ==========================
# SENSOR
# ==========================
# DHT11 para temperatura y humedad
dht_sensor = dht.DHT11(Pin(23))

# ==========================
# CONEXION WIFI (igual que wokwi.py)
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
# CONEXION MQTT (sin SSL, broker publico)
# ==========================
print("Conectando al servidor MQTT... ", end="")

# Conexion MQTT simple sin SSL (puerto 1883)
client = MQTTClient(
    client_id=MQTT_CLIENT_ID,
    server=MQTT_BROKER,
    port=1883  # Puerto estandar MQTT sin SSL
)
client.connect()
print("Conectado!")

# ==========================
# BUCLE PRINCIPAL (con manejo de errores de sensores)
# ==========================
prev_weather = ""
print("[?] Iniciando monitoreo de estacion meteorologica...")
print("[?] Sensor: DHT11 (temp/humedad)")

while True:
    try:
        print("Midiendo condiciones climaticas... ", end="")

        # Leer DHT11 (temperatura y humedad)
        dht_sensor.measure()
        temperature = dht_sensor.temperature()
        humidity = dht_sensor.humidity()

        message = ujson.dumps({
            "temperature": temperature,
            "humidity": humidity,
        })

        if message != prev_weather:
            print("Actualizado!")
            print("[?] DHT11 - Temp: {:.1f} degC, Humedad: {:.1f}%".format(temperature, humidity))
            print("[?] Reportando al topico MQTT {}: {}".format(MQTT_TOPIC, message))
            client.publish(MQTT_TOPIC, message)
            prev_weather = message
        else:
            print("Sin cambios")

    except OSError as e:
        print("[!] Error del sensor DHT11: {}".format(e))
        print("[?] Reintentando en 5 segundos...")
        time.sleep(5)
        continue

    except Exception as e:
        print("[!] Error inesperado: {}".format(e))
        print("[?] Reintentando en 3 segundos...")
        time.sleep(3)
        continue

    time.sleep(3)  # Esperar 3 segundos entre lecturas
