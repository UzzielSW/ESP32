from machine import Pin
from time import sleep

# Pines del ESP32 conectados a A, B, C, D del CD4511
A = Pin(23, Pin.OUT)
B = Pin(22, Pin.OUT)
C = Pin(21, Pin.OUT)
D = Pin(19, Pin.OUT)

# Funcion que envia un numero (0-9) al decodificador CD4511
def mostrar_numero(n):
    if n < 0 or n > 9:
        return

    # Convertir a binario 4 bits
    bin_str = "{:04b}".format(n)
    D.value(int(bin_str[0]))
    C.value(int(bin_str[1]))
    B.value(int(bin_str[2]))
    A.value(int(bin_str[3]))

# Secuencia 0-9 con pausa
while True:
    for numero in range(10):
        mostrar_numero(numero)
        sleep(1)