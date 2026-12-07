# Sensor de proximidad con ESP32 y MicroPython

Barra de progreso en una pantalla LCD 16x2 I2C que se llena a medida que un objeto se acerca a un sensor ultrasónico HC-SR04. En la fila superior se muestra la distancia en centímetros y en la inferior una barra de **80 niveles** que se mueve de forma suave al acercar o alejar la mano.

<!-- Arrastra aquí tu vídeo o GIF de demostración -->

---

## Componentes

| Componente | Cantidad |
|---|---|
| ESP32 DevKit (ESP32-WROOM-32) | 1 |
| Pantalla LCD 16x2 con módulo I2C (PCF8574) | 1 |
| Sensor ultrasónico HC-SR04 | 1 |
| Resistencias de 1 kΩ | 3 |
| Protoboard y cables dupont | — |

## Conexiones

| Componente | Pin | ESP32 |
|---|---|---|
| LCD I2C | VCC | VIN (5 V) |
| LCD I2C | GND | GND |
| LCD I2C | SDA | GPIO 21 |
| LCD I2C | SCL | GPIO 22 |
| HC-SR04 | VCC | VIN (5 V) |
| HC-SR04 | GND | GND |
| HC-SR04 | Trig | GPIO 25 |
| HC-SR04 | Echo | GPIO 34 **a través de un divisor de tensión** |

![Esquema del circuito](docs/esquema.png)

### ¿Por qué un divisor de tensión?

El pin Echo del HC-SR04 entrega **5 V**, pero los pines del ESP32 trabajan a **3,3 V**. Para no dañarlos, la señal pasa por un divisor de tensión formado por tres resistencias de 1 kΩ:

```
Echo ──[1 kΩ]──●──[1 kΩ]──[1 kΩ]── GND
               │
            GPIO 34  (≈ 3,3 V)
```

V_salida = 5 V × 2 kΩ / (1 kΩ + 2 kΩ) ≈ **3,3 V**

## Estructura del proyecto

```
├── main.py          Programa principal
├── lib/
│   └── lcd_i2c.py   Driver de la pantalla LCD I2C
└── docs/
    └── esquema.png  Esquema del circuito
```

## Instalación

1. **Instalar MicroPython en el ESP32.** Descargar el firmware `ESP32_GENERIC` desde [micropython.org](https://micropython.org/download/ESP32_GENERIC/) y grabarlo con esptool:
   ```
   pip install esptool mpremote
   python -m esptool --port COM3 erase-flash
   python -m esptool --port COM3 --baud 460800 write-flash 0x1000 ESP32_GENERIC-xxxx.bin
   ```
2. **Copiar el driver de la pantalla al ESP32:**
   ```
   mpremote connect COM3 cp lib/lcd_i2c.py :lcd_i2c.py
   ```
3. **Copiar el programa principal** para que se ejecute automáticamente al encender la placa:
   ```
   mpremote connect COM3 cp main.py :main.py
   mpremote connect COM3 reset
   ```

> Sustituir `COM3` por el puerto en el que aparezca el ESP32. Si la dirección I2C de la pantalla no es `0x27`, se puede comprobar con `i2c.scan()`.

## Cómo funciona

1. **Medición:** el ESP32 envía un pulso de 10 µs por Trig. El sensor emite un ultrasonido y mantiene Echo en alto mientras el eco vuelve. Con `time_pulse_us` se mide ese tiempo y se convierte a centímetros:
   `distancia = tiempo × 0,0343 / 2` (velocidad del sonido, ida y vuelta).
2. **Filtrado:** una media móvil exponencial suaviza las lecturas para que la barra no tiemble por el ruido del sensor.
3. **Barra de 80 niveles:** cada celda de la LCD tiene 5 columnas de píxeles. Se crean 5 caracteres personalizados (de 1 a 5 columnas rellenas), de modo que las 16 celdas permiten 16 × 5 = 80 niveles en lugar de solo 16.

## Ajustes

Al principio de `main.py`:

| Constante | Valor | Descripción |
|---|---|---|
| `DIST_MIN` | 3 cm | A esta distancia o menos, la barra está llena |
| `DIST_MAX` | 50 cm | A esta distancia o más, la barra está vacía |
| `SUAVIZADO` | 0.3 | Entre 0 y 1. Más bajo = más estable pero más lento |

## Qué aprendí

- Instalar MicroPython en un ESP32 y programarlo desde VS Code con `mpremote`.
- Comunicación **I2C**: direcciones, escaneo del bus y control de una LCD a través del PCF8574.
- Medir distancias con un sensor ultrasónico y adaptar niveles lógicos de **5 V a 3,3 V** con un divisor de tensión.
- Crear **caracteres personalizados** en una LCD HD44780 para conseguir una barra de alta resolución.
- Aplicar un **filtro de media móvil exponencial** para suavizar lecturas con ruido.

## Licencia

Este proyecto está bajo la licencia MIT. Consulta el archivo [LICENSE](LICENSE).
