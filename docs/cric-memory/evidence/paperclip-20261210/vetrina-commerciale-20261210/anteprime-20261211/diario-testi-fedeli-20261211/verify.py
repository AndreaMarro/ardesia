"""Verify only the approved text delta, then reuse every #434 boundary check."""
import sys
sys.dont_write_bytecode = True
from build import verify

if __name__ == "__main__":
    verify(sys.argv[1])
