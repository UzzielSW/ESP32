# Proyecto ESP32 - Estación Meteorológica MQTT

## 📋 Descripción

Este proyecto implementa una estación meteorológica usando un ESP32 que lee datos de sensores de temperatura, humedad y presión atmosférica, y los publica periódicamente a través de MQTT.

### Sensores Utilizados

- **BMP280**: Sensor de presión barométrica y temperatura
  - Temperatura en °C
  - Presión en hPa
  - Cálculo de altitud basado en presión

- **DHT11**: Sensor de temperatura y humedad
  - Temperatura en °C
  - Humedad relativa en %

## 🔌 Conexiones Hardware

### BMP280 (I2C)
- **VCC** → 3.3V
- **GND** → GND
- **SCL** → GPIO 22
- **SDA** → GPIO 21
- **Dirección I2C**: 0x76

### DHT11
- **VCC** → 3.3V
- **GND** → GND
- **Data** → GPIO 23

## 🌐 Configuración de Red

El proyecto requiere configuración de WiFi y MQTT antes de usar:

### Variables de Configuración en `main.py`:

```python
WIFI_SSID = "TU_RED_WIFI"
WIFI_PASS = "TU_CONTRASENA"
MQTT_SERVER = "mqtt-dashboard.com"
MQTT_PORT = 1883
MQTT_CLIENT_ID = "esp32-weather-brayan"
MQTT_TOPIC = "esp32-weather-brayan"
```

**⚠️ Importante**: Modifica las credenciales WiFi antes de cargar el código en tu ESP32.

## 📦 Estructura del Código

### 1. Conexión WiFi (`wifi_connect()`)
- Activa la interfaz WiFi del ESP32
- Intenta conectar a la red configurada
- Timeout de 30 intentos (15 segundos)
- Retorna `True` si la conexión es exitosa

### 2. Conexión MQTT (`mqtt_connect()`)
- Crea un cliente MQTT con el ID especificado
- Conecta al broker MQTT público
- Retorna el cliente MQTT o `None` en caso de error

### 3. Configuración BMP280
El código implementa comunicación I2C directa con el BMP280:

- **Inicialización**: Configura el sensor en modo normal con oversampling
- **Lectura de calibración**: Lee los coeficientes de calibración del sensor
- **Lectura de datos**: Obtiene valores ADC crudos de temperatura y presión
- **Compensación**: Aplica algoritmos de compensación para obtener valores precisos

#### Funciones principales:
- `read16_LE(reg)`: Lee registros de 16 bits en formato little-endian
- `readS16_LE(reg)`: Lee registros con signo de 16 bits
- `read_calibration_data()`: Lee todos los coeficientes de calibración
- `read_raw_data()`: Lee valores ADC sin procesar
- `compensate_temperature(adc_T)`: Calcula temperatura compensada
- `compensate_pressure(adc_P, t_fine)`: Calcula presión compensada

### 4. Configuración DHT11
- Sensor inicializado en GPIO 23
- Lectura con manejo de errores (try/except)

### 5. Bucle Principal
1. Lee datos del BMP280 (temperatura, presión, altitud)
2. Lee datos del DHT11 (temperatura, humedad)
3. Formatea los datos en JSON
4. Publica al broker MQTT
5. Espera 5 segundos antes de repetir

## 📤 Formato de Datos MQTT

Los datos se publican en formato JSON con la siguiente estructura:

```json
{
  "BMP280": {
    "temperatura": 25.43,
    "presion": 1013.25,
    "altitud": 15.32
  },
  "DHT11": {
    "temperatura": 24.50,
    "humedad": 65.00
  }
}
```

### Unidades:
- **Temperatura**: °C (grados Celsius)
- **Presión**: hPa (hectopascales)
- **Altitud**: m (metros)
- **Humedad**: % (porcentaje)

## 🔧 Requisitos

### Hardware:
- ESP32 (cualquier variante)
- Sensor BMP280
- Sensor DHT11
- Cables dupont para conexiones

### Software:
- MicroPython instalado en el ESP32
- Librería `umqtt.simple` disponible
- Librería `dht` (incluida en MicroPython)

### Dependencias:
El código requiere que la librería MQTT esté disponible en la ruta:
```
lib/umqtt/simple.py
```

## 🚀 Uso

1. **Configurar credenciales WiFi** en `main.py`
2. **Cargar el código** en el ESP32
3. **Asegurar conexiones** correctas de los sensores
4. **Verificar conexión WiFi** mediante mensajes en consola
5. **Monitorear datos** en el broker MQTT configurado

### Verificación:
Puedes suscribirte al topic MQTT usando cualquier cliente MQTT o herramientas online como:
- [MQTT Dashboard](https://www.hivemq.com/demos/websocket-client/)
- `mosquitto_sub` desde terminal

## 📊 Características

- ✅ Lectura simultánea de múltiples sensores
- ✅ Compensación de temperatura y presión según datasheet BMP280
- ✅ Manejo de errores robusto
- ✅ Formato JSON estructurado
- ✅ Reconexión automática en caso de fallo
- ✅ Publicación periódica cada 5 segundos

## ⚠️ Notas Importantes

1. **Seguridad**: Este ejemplo usa un broker MQTT público sin autenticación. Para producción, considera usar TLS/SSL y credenciales.

2. **Intervalo de publicación**: El intervalo de 5 segundos puede ser ajustado según tus necesidades. Para DHT11, un intervalo mínimo de 2 segundos es recomendado.

3. **Dirección I2C**: Si tu BMP280 usa una dirección diferente a 0x76, cámbiala en la variable `addr`.

4. **Precisión**: El cálculo de altitud es aproximado y depende de la presión al nivel del mar (usando 1013.25 hPa como referencia).

## 🔍 Solución de Problemas

### WiFi no conecta
- Verifica credenciales (SSID y contraseña)
- Asegúrate que la red esté en 2.4 GHz (ESP32 no soporta 5 GHz)
- Revisa el rango de señal

### MQTT no conecta
- Verifica conectividad a internet
- Comprueba que el broker esté disponible
- Revisa firewall/proxy si aplica

### BMP280 no responde
- Verifica conexiones I2C (SCL, SDA)
- Confirma dirección I2C con scanner
- Revisa alimentación (3.3V)

### DHT11 da errores
- Verifica conexión del pin de datos (GPIO 23)
- Asegura pull-up adecuado (interno del ESP32)
- DHT11 requiere mínimo 2 segundos entre lecturas
