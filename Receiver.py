# librerias para wifi y conexion entre ESP32
import network
import espnow

# librerio manejar pines
import machine

# libreria para manejar tiempo
import time

# tamaño de matriz
N = 8

# inicilizacion pin led
LED = machine.Pin(8, machine.Pin.OUT)
LED.value(0)

# inicializo pin conectados al shift register (75HC595)
DATA = machine.Pin(4, machine.Pin.OUT)
CLOCK = machine.Pin(6, machine.Pin.OUT)
LATCH = machine.Pin(7, machine.Pin.OUT)

# Red
wifi = network.WLAN(network.STA_IF)
wifi.active(True)

# ESPNow
e = espnow.ESPNow()
e.active(True)

# matriz NxN, cada byte corresponde a una fila
lista = [
    0,  ### 0 0 0 0 0 0 0 0
    126,  # 0 1 1 1 1 1 1 0
    66,  ## 0 1 0 0 0 0 1 0
    90,  ## 0 1 0 1 1 0 1 0
    90,  ## 0 1 0 1 1 0 1 0
    66,  ## 0 1 0 0 0 0 1 0
    126,  # 0 1 1 1 1 1 1 0
    0,  ### 0 0 0 0 0 0 0 0
]


# Funciones Matriz de LED
def shift_out(byte):
    for i in range((N - 1), -1, -1):
        bit = (byte >> i) & 1

        DATA.value(bit)

        CLOCK.value(1)
        CLOCK.value(0)


def enviar_16bits(filas, columnas):
    LATCH.value(0)

    shift_out(columnas)
    shift_out(filas)

    LATCH.value(1)
    LATCH.value(0)


def actualizar_matriz(numero_fila):
    global lista

    byte_filas = 1 << numero_fila
    byte_columnas = (~lista[numero_fila]) & 0xFF   # si necesito invertir
    enviar_16bits(byte_filas, byte_columnas)


def actualizar_lista():
    global lista
    #print("aca")
    host, msg = e.recv(0)

    #msg = False
    
    if msg:
        print("msg llego")
        # verificamos que se nos mando los N bytes correspondientes a las filas
        if len(msg) == N:
            lista = list(msg)

            print("matriz recibida:")
            print(lista)


print("main")

# bucle principal
while True:
    actualizar_lista()

    for fila in range(N):
        #print("for")
        actualizar_matriz(fila)

        time.sleep_us(500)
