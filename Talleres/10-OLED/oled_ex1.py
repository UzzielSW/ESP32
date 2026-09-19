from machine import Pin, I2C
from utime import sleep_ms
from ssd1306 import SSD1306_I2C
import framebuf

WIDTH = 128
HEIGHT = 64

def marco(oled):
    oled.line(0, 63, 127, 63, 1)
    oled.line(0, 0, 127, 0, 1)
    oled.line(0, 0, 0, 127, 1)
    oled.line(127, 0, 127, 63, 1)

i2c = I2C(scl = Pin(23), sda = Pin(22))

oled = SSD1306_I2C(WIDTH, HEIGHT, i2c)

oled.fill(0)
marco(oled)
temperatura = 25.7
humedad = 50.7
oled.text(f"Tem:{int(temperatura)}C|Hum:{int(humedad)}%", 3, 3)
oled.show()
