# 1. Conceptos esenciales sobre la comunicación MQTT

- [Conceptos y Documentacion](https://aprendiendoarduino.wordpress.com/2018/11/19/mqtt/)

## ¿Qué es MQTT?

MQTT (Message Queuing Telemetry Transport) es un protocolo de mensajería ligero diseñado para comunicaciones machine-to-machine (M2M) e Internet de las Cosas (IoT). Fue creado en 1999 y se caracteriza por su bajo consumo de ancho de banda y recursos, ideal para dispositivos con capacidades limitadas.

## Arquitectura MQTT

MQTT funciona con un modelo **publicador-suscriptor** (publish-subscribe) que se diferencia del modelo cliente-servidor tradicional:

- **Broker (Intermediario)**: Servidor central que recibe todos los mensajes de los publicadores y los distribuye a los suscriptores apropiados. Es el núcleo del sistema MQTT.
- **Cliente**: Cualquier dispositivo que se conecta al broker, puede ser publicador, suscriptor o ambos.
- **Publicador (Publisher)**: Cliente que envía mensajes a un topic específico.
- **Suscriptor (Subscriber)**: Cliente que se suscribe a uno o más topics para recibir mensajes.

## Topics (Temas)

Los topics son el mecanismo de enrutamiento en MQTT. Funcionan como direcciones jerárquicas usando barras diagonales:

```
casa/sala/temperatura
casa/sala/humedad
casa/cocina/temperatura
dispositivos/esp32/sensor1
```

**Wildcards** (comodines) para suscripciones:
- `+` (un nivel): `casa/+/temperatura` captura `casa/sala/temperatura` y `casa/cocina/temperatura`
- `#` (múltiples niveles): `casa/#` captura todos los topics bajo `casa/`

## Niveles de QoS (Quality of Service)

MQTT ofrece tres niveles de garantía de entrega:

**QoS 0 - At most once (Como máximo una vez)**
- Sin confirmación
- El mensaje se envía una sola vez, sin garantía de entrega
- Más rápido y eficiente
- Uso: datos no críticos que se envían frecuentemente

**QoS 1 - At least once (Al menos una vez)**
- Con confirmación (ACK)
- Garantiza que el mensaje llega al menos una vez
- Puede haber duplicados
- Uso: datos importantes donde duplicados no son problema

**QoS 2 - Exactly once (Exactamente una vez)**
- Proceso de confirmación en dos fases
- Garantiza entrega única sin duplicados
- Mayor overhead de red
- Uso: datos críticos donde duplicados causarían problemas

## Retained Messages (Mensajes Retenidos)

Un mensaje con flag `retain=True` es almacenado por el broker. Cuando un nuevo cliente se suscribe al topic, recibe inmediatamente el último mensaje retenido, sin esperar a una nueva publicación. Útil para estados o configuraciones.

## Last Will and Testament (LWT)

Mecanismo que permite definir un mensaje que el broker publicará automáticamente si el cliente se desconecta inesperadamente. Se configura al establecer la conexión:

```python
# Ejemplo conceptual
client.set_last_will(topic="dispositivos/esp32/estado",
                     message="offline",
                     qos=1,
                     retain=True)
```

## Keep Alive

Intervalo de tiempo (en segundos) en el que el cliente debe comunicarse con el broker. Si no hay actividad, se envía un paquete PINGREQ para mantener la conexión viva. Típicamente entre 60-120 segundos.

## Clean Session

- **Clean Session = True**: El broker no guarda información de la sesión anterior (suscripciones, mensajes pendientes). Inicia desde cero.
- **Clean Session = False**: El broker mantiene la sesión y mensajes QoS 1/2 pendientes para cuando el cliente se reconecte.

## Ventajas de MQTT

1. **Ligero**: Headers pequeños (2 bytes mínimo)
2. **Eficiente**: Ideal para conexiones de ancho de banda limitado
3. **Bidireccional**: Comunicación en ambas direcciones
4. **Escalable**: Un broker puede manejar miles de clientes
5. **Confiable**: Múltiples niveles QoS según necesidad
6. **Desacoplamiento**: Publicadores y suscriptores no necesitan conocerse

## Seguridad

MQTT soporta:
- **Autenticación**: Usuario y contraseña
- **Encriptación**: TLS/SSL (MQTTS en puerto 8883)
- **Autorización**: Control de acceso a topics específicos

### Puertos MQTT y Seguridad

Los puertos 1883 y 8883 se utilizan en MQTT para diferenciar entre la comunicación no segura y la segura:

#### Puerto 1883 (MQTT no seguro)
- **Uso**: Se utiliza para la comunicación MQTT estándar, que no está cifrada (TCP/IP)
- **Seguridad**: No cifra los datos, lo que significa que los mensajes pueden ser interceptados y leídos por terceros en una red
- **Consideraciones**: A menudo se utiliza en entornos de prueba o redes internas donde la seguridad no es una preocupación primordial. Sin embargo, su uso en entornos públicos o con datos sensibles puede ser riesgoso

#### Puerto 8883 (MQTT seguro)
- **Uso**: Se emplea para conexiones de MQTT sobre SSL/TLS (MQTTS), que son seguras
- **Seguridad**: Cifra los mensajes, proporcionando una capa de seguridad para proteger los datos en tránsito
- **Consideraciones**: Es la opción recomendada para aplicaciones que manejan información sensible o que requieren una transmisión segura, como servicios financieros, atención médica o cualquier otro sector sensible

### Certificados SSL/TLS

Para establecer conexiones seguras MQTT (puerto 8883), se utilizan certificados digitales:

#### Tipos de Certificados
- **Certificados de Autoridad Certificadora (CA)**: Certificados raíz que validan la autenticidad del broker
- **Certificados de Cliente**: Opcionales, para autenticación mutua entre cliente y broker
- **Certificados de Servidor**: Certificados del broker que validan su identidad

#### Consideraciones de Seguridad
- **Validación de certificados**: Siempre verificar la validez y autenticidad de los certificados
- **Renovación**: Los certificados tienen fecha de expiración y deben renovarse periódicamente
- **Almacenamiento seguro**: Los certificados privados deben almacenarse de forma segura en el dispositivo
- **Cifrado fuerte**: Usar algoritmos de cifrado robustos (TLS 1.2 o superior)

# 2. Conceptos esenciales sobre Blynk IoT y cómo implementa los conceptos de MQTT

## ¿Qué es Blynk IoT?

Blynk IoT es una plataforma completa para Internet de las Cosas que permite crear aplicaciones móviles y web para controlar y monitorear dispositivos hardware.

## Arquitectura de Blynk IoT

Blynk IoT consta de tres componentes principales:

1. **Blynk App/Web**: Aplicación móvil (iOS/Android) o consola web donde se crea la interfaz de usuario
2. **Blynk Cloud**: Servidor en la nube que maneja la comunicación entre la app y el hardware
3. **Cliente MQTT**: Implementación MQTT en el hardware (ESP32, Arduino, etc.) que se conecta al broker

## Datastreams en Blynk IoT

Los **Datastreams** son canales de comunicación bidireccionales entre el hardware y la aplicación. Son el núcleo de la comunicación de datos en Blynk IoT:

**Características:**
- Cada Datastream tiene un ID único (V0, V1, V2, V3, etc.)
- Define el tipo de dato (integer, double, string, enum)
- Establece rangos mínimo/máximo
- Configura unidades de medida
- Puede tener valores por defecto
- Mantiene el último valor conocido en el servidor

**Tipos de Datastreams:**
- **Integer**: Números enteros
- **Double**: Números decimales
- **String**: Cadenas de texto
- **Enum**: Lista de valores predefinidos

## Estructura de Topics MQTT en Blynk IoT

Blynk IoT implementa MQTT usando una estructura de topics específica:

### Topics principales

**Para enviar datos desde el dispositivo a Blynk:**
```
downlink/ds/{datastream_id}
```
Ejemplo: `downlink/ds/temperature` o `downlink/ds/v0`

**Para recibir comandos desde Blynk al dispositivo:**
```
uplink/ds/{datastream_id}
```

**Topic para actualización múltiple de datos:**
```
downlink/ds
```

**Topic para solicitar estado actual:**
```
uplink/ds/request
```

### Nomenclatura de Datastreams en Topics

Los datastreams pueden referenciarse de dos formas:
- Por ID virtual: `v0`, `v1`, `v2`
- Por alias personalizado: `temperature`, `humidity`, `led_status`

## Broker MQTT de Blynk IoT

Blynk IoT proporciona su propio broker MQTT en la nube:

**Conexión:**
- **Host**: `blynk.cloud`
- **Puerto sin encriptación**: `1883`
- **Puerto con SSL/TLS**: `8883` (recomendado para producción)

#### Configuración de Puertos en Blynk IoT

**Puerto 1883 (No seguro):**
- Ideal para desarrollo y pruebas
- No requiere certificados SSL
- Conexión más rápida y menor consumo de recursos
- **Riesgo**: Datos transmitidos en texto plano

**Puerto 8883 (Seguro):**
- Obligatorio para aplicaciones en producción
- Requiere configuración SSL/TLS
- Datos cifrados en tránsito
- **Ventaja**: Protección completa de la comunicación

#### Certificados para Blynk IoT

Blynk IoT utiliza certificados SSL estándar para conexiones seguras:

**Certificado CA de Blynk:**
- Blynk proporciona su propio certificado CA
- Se puede descargar desde la consola de Blynk IoT
- Archivo: `ISRG_Root_X1.der` (incluido en el proyecto)

**Implementación en ESP32:**
```python
import ssl
from umqtt.simple import MQTTClient

# Cargar certificado CA de Blynk
ssl_context = ssl.create_default_context(ssl.PROTOCOL_TLS_CLIENT)
ssl_context.load_verify_locations("ISRG_Root_X1.der")

# Conexión segura a Blynk IoT
client = MQTTClient("esp32_device", "blynk.cloud", 8883,
                   user="device", password="tu_auth_token",
                   ssl=ssl_context)
```

## Autenticación MQTT en Blynk IoT

Blynk IoT usa credenciales específicas para MQTT:

**Parámetros de conexión:**
- **Client ID**: Identificador único del dispositivo (puede ser cualquier string único)
- **Username**: `device` (palabra fija)
- **Password**: El **Auth Token** del dispositivo generado en la plataforma

El **Auth Token** es una cadena alfanumérica única (ej: `a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6`) que se genera al crear un dispositivo en la consola de Blynk IoT.

## Configuración de Device en Blynk IoT

Para usar MQTT con Blynk IoT necesitas seguir estos pasos:

1. **Crear una Template** (plantilla del dispositivo):
   - Define el tipo de hardware
   - Configura Datastreams
   - Diseña el dashboard básico

2. **Configurar Datastreams**:
   - Asignar IDs (V0, V1, V2...)
   - Definir tipo de dato
   - Establecer rango y unidades
   - Opcionalmente asignar alias

3. **Crear un Device** basado en la template:
   - Genera automáticamente un Auth Token
   - Puede tener nombre personalizado

4. **Obtener credenciales MQTT**:
   - Auth Token visible en Device Info
   - Username siempre es `device`

5. **Configurar el Dashboard**:
   - Agregar widgets
   - Vincular widgets a Datastreams

## Widgets y su vinculación a Datastreams

Los widgets de la interfaz se vinculan a Datastreams específicos para visualizar o controlar datos:

**Widgets de visualización:**
- **Gauge**: Visualización analógica/digital de valores numéricos
- **Label**: Mostrar texto o valores con formato
- **Chart**: Gráficos históricos de series temporales
- **SuperChart**: Gráficos avanzados con múltiples series
- **LED**: Indicador de estado on/off

**Widgets de control:**
- **Button**: Enviar comandos on/off al dispositivo
- **Switch**: Toggle entre estados
- **Slider**: Ajustar valores numéricos
- **Styled Button**: Botón con estilos personalizados

**Widgets de texto:**
- **Terminal**: Depuración y logs de texto
- **LCD**: Display virtual de texto

Cada widget se asocia a uno o más Datastreams durante la configuración.

## Formato de Mensajes MQTT en Blynk IoT

### Envío de valor único

**Formato simple (texto plano):**
```
23.5
```

**Topic:**
```
downlink/ds/v0
```

### Envío de múltiples valores

**Formato JSON:**
```json
{
  "v0": 23.5,
  "v1": 65.2,
  "v2": "Sensor OK"
}
```

**Topic:**
```
downlink/ds
```

### Recepción de comandos

Cuando un usuario interactúa con un widget, Blynk publica en:
```
uplink/ds/v0
```

Con payload:
```
1
```
(para un botón activado, por ejemplo)

## QoS en Blynk IoT

Blynk IoT recomienda:

- **QoS 0**: Para datos que se envían con alta frecuencia y donde perder un mensaje ocasional no es crítico
- **QoS 1**: Para datos importantes que deben llegar (recomendado para la mayoría de casos)
- **QoS 2**: Generalmente no necesario, mayor overhead sin beneficio significativo

## Parámetros de Conexión MQTT

**Keep Alive:**
- Rango recomendado: 45-60 segundos
- Mantiene la conexión activa
- Blynk detecta desconexiones automáticamente

**Clean Session:**
- Generalmente `True` para dispositivos IoT simples
- `False` si necesitas mantener suscripciones entre reconexiones

**Last Will and Testament (LWT):**
Puedes configurar un mensaje LWT para notificar desconexiones:
```python
topic: "downlink/ds/connection"
message: "offline"
qos: 1
retain: True
```

## Estado del Dispositivo en Blynk IoT

Blynk IoT mantiene automáticamente el estado de conexión:
- **Online**: Dispositivo conectado y comunicándose
- **Offline**: Sin comunicación con el broker

Esto se visualiza en la interfaz y puede usarse para automatizaciones.

## Eventos y Notificaciones

Blynk IoT permite enviar eventos mediante MQTT:

**Topic para eventos:**
```
downlink/events/{event_code}
```

**Payload:**
```
Event description text
```

Los eventos pueden configurarse para:
- Enviar notificaciones push
- Enviar emails
- Registrar en timeline
- Activar automatizaciones

## Metadata del Dispositivo

Puedes enviar información adicional del dispositivo:

**Topics de metadata:**
```
downlink/meta/firmware
downlink/meta/version
downlink/meta/location
```

## Best Practices para MQTT en Blynk IoT

1. Usar **QoS 1** para datos críticos
2. Implementar **reconexión automática** en caso de pérdida de conexión
3. Validar datos antes de publicar
4. No exceder los **rate limits** del plan
5. Usar **SSL/TLS** (puerto 8883) en producción
6. Implementar manejo de errores robusto
7. Monitorear el estado de conexión constantemente
