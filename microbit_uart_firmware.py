"""
Micro:bit MicroPython firmware for UART (edge connector) comms + motor control.

Wire to Raspberry Pi UART (3.3V logic only):
- micro:bit P0 (TX) -> Pi GPIO15 (RXD)
- micro:bit P1 (RX) <- Pi GPIO14 (TXD)
- GND to GND

Adjust motor and sensor pin mappings below to your driver/sensors.
Protocol: newline-delimited JSON. Examples:
  From Pi: {"cmd":"motors","left":50,"right":-30}
  From uBit: {"sensors":{"left":512,"right":478}}
"""
from microbit import *  # type: ignore
import json

# ----- Pin mappings: adjust to your hardware -----
# Two DC motors via H-bridge: PWM for speed, digital for direction
LEFT_PWM = pin8
LEFT_DIR = pin12
RIGHT_PWM = pin1
RIGHT_DIR = pin2

# Track sensors (analog reflectance, adjust pins)
SENSE_LEFT = pin0
SENSE_RIGHT = pin3

# UART on edge connector P0/P1 by default; we explicitly init on 115200.
uart.init(baudrate=115200, tx=pin0, rx=pin1)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def set_motor(pwm_pin, dir_pin, val_pct):
    # val_pct: -100..100. Map to 0..1023 PWM, dir as digital.
    val_pct = clamp(val_pct, -100, 100)
    direction = 1 if val_pct >= 0 else 0
    dir_pin.write_digital(direction)
    duty = int(abs(val_pct) * 10.23)  # 0..1023
    pwm_pin.write_analog(duty)


def set_motors(left_pct, right_pct):
    set_motor(LEFT_PWM, LEFT_DIR, left_pct)
    set_motor(RIGHT_PWM, RIGHT_DIR, right_pct)


def read_sensors():
    # Return raw analog readings (0..1023)
    return SENSE_LEFT.read_analog(), SENSE_RIGHT.read_analog()


def try_read_line():
    if uart.any():
        raw = uart.readline()
        if raw:
            try:
                return raw.decode('utf-8').strip()
            except Exception:
                return None
    return None


def handle_msg(msg):
    try:
        data = json.loads(msg)
    except Exception:
        return
    if isinstance(data, dict) and data.get('cmd') == 'motors':
        l = int(data.get('left', 0))
        r = int(data.get('right', 0))
        set_motors(l, r)


last_tx = running_time()
while True:
    # Process inbound commands
    line = try_read_line()
    if line:
        handle_msg(line)

    # Send telemetry ~10 Hz
    now = running_time()
    if now - last_tx >= 100:
        sl, sr = read_sensors()
        payload = {"sensors": {"left": sl, "right": sr}}
        uart.write(json.dumps(payload) + "\n")
        last_tx = now

    sleep(5)

