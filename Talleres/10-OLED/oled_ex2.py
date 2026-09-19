"""
OLED with MicroPython

Useful links:
# https://docs.micropython.org/en/latest/library/framebuf.html
# https://micropython-workshop.readthedocs.io/en/latest/pages/shields/oled.html
# http://javl.github.io/image2cpp/
para las imagenes se debe configurar el tamano de 128x64.
"""

from machine import Pin, I2C, ADC
from utime import sleep_ms
from ssd1306 import SSD1306_I2C
import framebuf
from assets import *


def _draw_axes(vpts, hpts, var):
    """Helper function to draw axes and labels"""
    oled.vline(vpts[0], vpts[1], vpts[2], 1)  # x, y, h
    oled.hline(hpts[0], hpts[1], hpts[2], 1)  # x, y, w
    oled.text(str(round(var[0], 1)), vpts[0] - 25, hpts[1] - 5)
    oled.text(str(round(var[1], 1)), vpts[0] - 25, vpts[1])


def plot_time(yp, t, x, y, var=[0.0, 3.3], vpts=[25, 16, 40], hpts=[25, 55, 112]):
    """ "
    Graph function of the Cartesian plane in relation to time:

    plot_time(yp, t, x, y, var = [0.0,3.3], vpts=[25, 16, 40], hpts = [25, 55, 112]):

    yp: dependent variable
    t: time (used while the Cartesian plane is not complete)
    x: List of two positions of variable x, x[0] is the position in past x and x[1] position of current x.
    y: List of two positions of the variable y, y[0] is the position in y past and y[1] position of current x.
    var = [0.0,3.3]: Magnitude of the variable (default voltage)
    vpts = [25, 16, 40]: points on the vertical y axis.
    hpts = [25, 55, 112]: points on the vertical x axis.

    Example:
    #Global Variables
    t = 0
    y = [55, 55]
    x = [25, 25]
    #Function:
    volts = pot.read_u16 () * FACTOR
    t, x, y = plot_time (volts, t, x, y)
    sleep_ms (500)
    """
    _draw_axes(vpts, hpts, var)

    # y - axis interpolation
    y[1] = int((yp - var[0]) / (var[1] - var[0]) * (vpts[1] - hpts[1]) + hpts[1])
    x[1] = min(x[0] + 1, hpts[2]) if t < hpts[2] - hpts[0] else hpts[2]

    # Plot the line
    oled.line(x[0], y[0], x[1], y[1], 1)
    oled.show()

    # Update past values
    y[0], x[0] = y[1], x[1]

    # If you have already reached the end of the graph then ...
    if t > hpts[2] - hpts[0]:
        # Erases the first few pixels of the graph and the y-axis.
        oled.fill_rect(vpts[0], vpts[1], 2, vpts[2], 0)
        # Clears the entire y-axis scale
        oled.fill_rect(vpts[0] - 25, vpts[1], vpts[0], vpts[2] + 5, 0)
        # shifts the graph one pixel to the left
        oled.scroll(-1, 0)
        _draw_axes(vpts, hpts, var)
    else:
        t += 1

    return t, x, y


def leer_voltaje_promedio(sensor, muestras=10, fc=(3.3 / 4095)):
    return sum(sensor.read() for _ in range(muestras)) / muestras * fc


if __name__ == "__main__":
    WIDTH = 128
    HEIGHT = 64
    FACTOR = 3.3 / 4095

    i2c = I2C(scl=Pin(23), sda=Pin(22))
    pot = ADC(32)
    pot.atten(ADC.ATTN_11DB)
    pot.width(ADC.WIDTH_12BIT)

    oled = SSD1306_I2C(WIDTH, HEIGHT, i2c)

    buffer = bytearray(iron)

    fb = framebuf.FrameBuffer(buffer, WIDTH, HEIGHT, framebuf.MONO_HLSB)

    # Global Variables
    t = 0
    y = [55, 55]
    x = [25, 25]

    # Image
    oled.fill(0)
    oled.blit(fb, 0, 0)
    for i in range(6):
        oled.invert(i % 2 == 0)
        sleep_ms(1000)
        oled.show()
    oled.fill(0)

    while True:
        volts = leer_voltaje_promedio(pot, muestras=10, fc=FACTOR)
        t, x, y = plot_time(volts, t, x, y)
        oled.fill_rect(0, 0, 120, 15, 0)
        oled.text(f"Volts: {round(volts, 1)}", 0, 0)
        oled.show()
        sleep_ms(500)
