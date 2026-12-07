"""Prefix each stdin line with seconds since start. Used to time Claude Code's stream-json."""
import sys
import time

start = time.monotonic()
for line in sys.stdin:
    sys.stdout.write(f"{time.monotonic() - start:.3f}\t{line}")
    sys.stdout.flush()
