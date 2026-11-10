"""Reads GSR samples from the Circuit Playground over USB serial.

The firmware prints one line per reading, `(value,min,max)`, where min and
max are its calibration since the last reset. A background thread opens the
first USB serial port it finds, keeps the recent readings in memory, and
reconnects whenever the board is unplugged or the port is busy.
"""

import glob
import threading
import time
from collections import deque

import serial

PORT_PATTERN = '/dev/cu.usbmodem*'
BAUD = 115200


def parse_line(line):
    """Return (value, min, max) from a `(value,min,max)` line, or None for anything else."""
    parts = line.strip().strip('()').split(',')
    try:
        value, low, high = (int(part) for part in parts)
    except ValueError:
        return None
    return value, low, high


class SerialReader:
    def __init__(self, maxlen=6000):
        self.port = None
        self._conn = None
        self._samples = deque(maxlen=maxlen)  # (seq, unix time, value, min, max)
        self._seq = 0
        self._lock = threading.Lock()
        self._thread = None

    def start(self):
        with self._lock:
            if self._thread is None:
                self._thread = threading.Thread(target=self._run, daemon=True)
                self._thread.start()

    def add(self, value, low, high, at=None):
        with self._lock:
            self._seq += 1
            self._samples.append((self._seq, at or time.time(), value, low, high))

    def since(self, seq):
        """Samples newer than `seq`, oldest first."""
        with self._lock:
            return [sample for sample in self._samples if sample[0] > seq]

    def send(self, command):
        """Send a one-line command to the board. Returns False if it isn't connected."""
        conn = self._conn
        if conn is None:
            return False
        try:
            conn.write(f'{command}\n'.encode())
        except serial.SerialException, OSError:
            return False
        return True

    def _run(self):
        while True:
            ports = sorted(glob.glob(PORT_PATTERN))
            if not ports:
                self.port = None
                time.sleep(1)
                continue
            try:
                with serial.Serial(ports[0], BAUD, timeout=1) as conn:
                    self._conn, self.port = conn, ports[0]
                    while True:
                        sample = parse_line(conn.readline().decode(errors='replace'))
                        if sample is not None:
                            self.add(*sample)
            except serial.SerialException, OSError:
                pass
            self._conn, self.port = None, None
            time.sleep(1)


reader = SerialReader()
