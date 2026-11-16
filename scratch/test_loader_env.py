import os, sys, zlib, marshal
from pathlib import Path
from cryptography.fernet import Fernet

source = """
import sys, os
print("Running inside encrypted payload!")
print("__name__ is:", __name__)
print("__file__ is:", __file__)
print("sys.frozen is:", getattr(sys, 'frozen', False))
"""

code_obj = compile(source, "<core>", "exec")
compressed = zlib.compress(marshal.dumps(code_obj), 9)
key = Fernet.generate_key()
blob = Fernet(key).encrypt(compressed)

# Simulation of loader script
glb = {
    '__name__': '__main__',
    '__file__': os.path.abspath(__file__),
    '__builtins__': __builtins__,
    'sys': sys,
    'os': os,
}
decrypted_code = marshal.loads(zlib.decompress(Fernet(key).decrypt(blob)))
exec(decrypted_code, glb)
