import time

class LCD:
    def __init__(self, i2c, addr=0x27, cols=16, rows=2):
        self.i2c = i2c
        self.addr = addr
        self.cols = cols
        self.rows = rows
        self.luz = 0x08
        time.sleep_ms(50)
        for _ in range(3):
            self._enviar_nibble(0x30)
            time.sleep_ms(5)
        self._enviar_nibble(0x20)
        time.sleep_ms(1)
        self._comando(0x28)
        self._comando(0x0C)
        self._comando(0x06)
        self.limpiar()

    def _escribir_i2c(self, dato):
        self.i2c.writeto(self.addr, bytes([dato | self.luz]))

    def _enviar_nibble(self, dato):
        self._escribir_i2c(dato | 0x04)
        self._escribir_i2c(dato & ~0x04)

    def _enviar_byte(self, valor, rs):
        self._enviar_nibble((valor & 0xF0) | rs)
        self._enviar_nibble(((valor << 4) & 0xF0) | rs)

    def _comando(self, cmd):
        self._enviar_byte(cmd, 0)

    def limpiar(self):
        self._comando(0x01)
        time.sleep_ms(2)

    def mover(self, columna, fila):
        inicio_fila = [0x00, 0x40]
        self._comando(0x80 | (columna + inicio_fila[fila]))

    def escribir(self, texto):
        for letra in texto:
            self._enviar_byte(ord(letra), 1)

    def escribir_byte(self, valor):
        self._enviar_byte(valor, 1)

    def crear_caracter(self, posicion, patron):
        self._comando(0x40 | ((posicion & 7) << 3))
        for fila in patron:
            self._enviar_byte(fila, 1)

    def luz_fondo(self, encendida):
        self.luz = 0x08 if encendida else 0x00
        self._escribir_i2c(0)