import os, sys, zlib, marshal, base64
from pathlib import Path
from cryptography.fernet import Fernet

server_path = Path("server.py")
source = server_path.read_text(encoding="utf-8")

# 1. Compile source into bytecode
code_obj = compile(source, "<make_vso_core>", "exec")
marshaled = marshal.dumps(code_obj)
compressed = zlib.compress(marshaled, 9)

# 2. Encrypt
key = Fernet.generate_key()
cipher = Fernet(key)
encrypted_blob = cipher.encrypt(compressed)

print(f"Original source size: {len(source):,} bytes")
print(f"Marshaled bytecode: {len(marshaled):,} bytes")
print(f"Compressed + Encrypted: {len(encrypted_blob):,} bytes")

# 3. Simulate loader
decrypted = cipher.decrypt(encrypted_blob)
restored_marshaled = zlib.decompress(decrypted)
restored_code = marshal.loads(restored_marshaled)

# Verify code object attributes
print(f"Restored code object: {restored_code.co_name}, consts: {len(restored_code.co_consts)}")
print("[SUCCESS] In-memory compilation, encryption, and restoration works perfectly!")
