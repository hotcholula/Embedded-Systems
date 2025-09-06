#!/usr/bin/env python3
"""
Pi-side orchestrator for camera capture and micro:bit comms via UART.

Features:
- Opens `/dev/serial0` (GPIO14/15) by default for micro:bit UART @ 115200.
- Sends/receives newline-delimited JSON messages.
- Optional: triggers camera captures by shelling out to testcam.py.

Requires: `pip3 install pyserial`
Wire: micro:bit P0=TX -> Pi GPIO15(RXD), P1=RX <- Pi GPIO14(TXD), GND-GND.
"""
import argparse
import json
import os
import subprocess
import sys
import threading
import time

try:
    import serial  # type: ignore
except Exception as e:
    serial = None


def _log(msg: str):
    print(msg, flush=True)


class MicrobitLink:
    def __init__(self, port: str = "/dev/serial0", baud: int = 115200):
        if serial is None:
            raise RuntimeError("pyserial not installed. Run: pip3 install pyserial")
        self.ser = serial.Serial(port=port, baudrate=baud, timeout=0.1)
        self._rx_thread = None
        self._stop = threading.Event()
        self.on_message = None  # type: ignore

    def start(self):
        self._stop.clear()
        self._rx_thread = threading.Thread(target=self._reader, daemon=True)
        self._rx_thread.start()

    def close(self):
        self._stop.set()
        if self._rx_thread:
            self._rx_thread.join(timeout=1)
        self.ser.close()

    def send(self, obj: dict):
        line = json.dumps(obj) + "\n"
        self.ser.write(line.encode("utf-8"))

    def _reader(self):
        buf = b""
        while not self._stop.is_set():
            try:
                chunk = self.ser.read(256)
            except Exception:
                time.sleep(0.05)
                continue
            if not chunk:
                continue
            buf += chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line.decode("utf-8"))
                except Exception:
                    _log(f"RX (raw): {line!r}")
                    continue
                if self.on_message:
                    try:
                        self.on_message(msg)
                    except Exception as e:
                        _log(f"on_message error: {e}")


def run_capture(count: int, interval: float, prefix: str = "capture"):
    cmd = [sys.executable, os.path.join(os.path.dirname(__file__), "testcam.py"),
           "--count", str(count), "--interval", str(interval), "--prefix", prefix]
    _log(f"Launching capture: {cmd}")
    return subprocess.call(cmd)


def main():
    ap = argparse.ArgumentParser(description="Pi orchestrator for micro:bit + camera")
    ap.add_argument("--port", default="/dev/serial0", help="UART device for micro:bit")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--listen", action="store_true", help="Print incoming sensor telemetry")
    ap.add_argument("--motor", nargs=2, type=int, metavar=("LEFT", "RIGHT"), help="Set motor speeds -100..100")
    ap.add_argument("--capture", type=int, default=0, help="Take N photos via testcam.py")
    ap.add_argument("--interval", type=float, default=0.5, help="Seconds between photos")
    ap.add_argument("--prefix", type=str, default="robot", help="Filename prefix for photos")
    args = ap.parse_args()

    link = None
    try:
        link = MicrobitLink(args.port, args.baud)
        link.on_message = lambda m: _log(f"RX: {m}")
        link.start()

        if args.motor is not None:
            l, r = args.motor
            link.send({"cmd": "motors", "left": l, "right": r})

        if args.capture > 0:
            rc = run_capture(args.capture, args.interval, args.prefix)
            _log(f"Capture finished rc={rc}")
            # Optionally notify micro:bit
            link.send({"evt": "capture_done", "count": args.capture})

        if args.listen:
            _log("Listening for telemetry. Ctrl-C to exit.")
            while True:
                time.sleep(0.2)
        else:
            # brief wait to flush messages
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        _log(f"Error: {e}")
        sys.exit(1)
    finally:
        if link:
            link.close()


if __name__ == "__main__":
    main()

