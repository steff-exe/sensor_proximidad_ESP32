from machine import I2C, Pin, time_pulse_us    #Hardware ESP32 (Micropython: módulo machine)
from lcd_i2c import LCD                        #Librería para el LCD I2C 
import time                                    #Funciones de tiempo

#Distancias de lectura solo de la barra LCD (notar cambios cómodos)
DIST_MIN = 3      # ≤3cm = barra llena del LCD      
DIST_MAX = 50     # ≥50cm = barra vacía del LCD    
SUAVIZADO = 0.3   #Suavizado del 30% de diferencia con la nueva medición 

comunicacion = I2C(0, sda=Pin(21), scl=Pin(22))    #Declara los pines I2C del LCD, 0 = primer bus de datos de comunicación I2C
pantalla = LCD(comunicacion, addr=0x27)            #Inicializa la pantalla usando el bus y su dirección detectada
trig = Pin(25, Pin.OUT)                            #Declarar TRIGGER como salida (manda un pulso)
echo = Pin(34, Pin.IN)                             #Declarar ECHO como entrada (escucha ese pulso)


#Caracteres personalizados para la barra LCD: 16 celdas en total, cada celda se compone 5px de largo y 8px de alto
columnas = [0b10000, 0b11000, 0b11100, 0b11110, 0b11111]    #Patrón de una fila (De 1 → 5 píxeles encendidos)
for i, fila in enumerate(columnas):                         # i = posición (0-4), fila = patrón
    pantalla.crear_caracter(i, [fila] * 8)                  #Guarda el carácter i repitiendo el patrón en las 8 filas

#Medir distancia en cm (None si no hay eco)
def medir_cm():
    trig.value(0)                                 #Fuerza TRIGGER en bajo para empezar limpio
    time.sleep_us(2)
    trig.value(1)                                 #Pulso de disparo de 10 us
    time.sleep_us(10)
    trig.value(0)
    duracion = time_pulse_us(echo, 1, 30000)      # us que ECHO está en alto (máx 30 ms de espera)
    if duracion < 0:                              #None = no volvió el eco
        return None
    return duracion * 0.0343 / 2                  # us * velocidad del sonido (cm/us) / 2 (ida y vuelta)

#Dibuja la barra en la fila, de 0 a 80 (16 celdas * 5 columnas)
def dibujar_barra(nivel):
    llenas = nivel // 5                           #Número de celdas completas
    resto = nivel % 5                             #Columnas sobrantes para la celda parcial
    pantalla.mover(0, 1)                          #Cursor al inicio de la fila de abajo
    for celda in range(16):                       #Recorre las 16 celdas
        if celda < llenas:
            pantalla.escribir_byte(4)             #Celda llena (carácter 4)
        elif celda == llenas and resto > 0:
            pantalla.escribir_byte(resto - 1)     #Celda parcial (carácter 0 a 3)
        else:
            pantalla.escribir(" ")                #Celda vacía (borra restos anteriores)

suavizada = None                                  #Distancia filtrada (vacía hasta la primera medida)

#Actualización de la pantalla LCD
while True:
    d = medir_cm()                                #Nueva medida del sensor
    pantalla.mover(0, 0)                          #Cursor al inicio de la fila de arriba
    if d is None:                                 #Sin eco = aviso y barra vacía
        pantalla.escribir("Fuera de rango  ")     #Espacios finales para completar 16 caracteres
        dibujar_barra(0)
    else:
        if suavizada is None:                     #Primera medida: se usa tal cual
            suavizada = d
        else:                                     
            suavizada = suavizada + SUAVIZADO * (d - suavizada)   #Filtro: acerca el valor mostrado un 30 % a la medida nueva

        texto = "Dist: {:5.1f} cm".format(suavizada)              #Distancia con 1 decimal en 5 caracteres fijos
        pantalla.escribir("{:<16}".format(texto))                 #Rellena con espacios hasta 16 caracteres

        proximidad = (DIST_MAX - suavizada) / (DIST_MAX - DIST_MIN)   # 0 = lejos, 1 = cerca
        proximidad = max(0, min(1, proximidad))                       #Limita el valor entre 0 y 1
        dibujar_barra(int(proximidad * 80 + 0.5))                     #Convierte nivel 0 → 80 (redondeado)

    time.sleep_ms(100)                                                #Espera 100 ms