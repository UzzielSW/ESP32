from machine import Pin
from time import sleep

# Pines del ESP32 conectados a A, B, C, D, E (5 bits)
A = Pin(23, Pin.OUT)
B = Pin(22, Pin.OUT)
C = Pin(21, Pin.OUT)
D = Pin(19, Pin.OUT)
E = Pin(18, Pin.OUT)

# Funcion que envia un numero (0-31) utilizando 5 bits
def mostrar_numero(n):
    if n < 0 or n > 31:
        return

    # Convertir a binario 5 bits
    bin_str = "{:05b}".format(n)
    E.value(int(bin_str[0]))
    D.value(int(bin_str[1]))
    C.value(int(bin_str[2]))
    B.value(int(bin_str[3]))
    A.value(int(bin_str[4]))

# Secuencia 0-31 con pausa
while True:
    for numero in range(32):
        mostrar_numero(numero)
        sleep(1)

