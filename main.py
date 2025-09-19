from machine import Pin
from utime import sleep

led = Pin(25, Pin.OUT)

while True:
    led.value(not led.value())
    sleep(1)