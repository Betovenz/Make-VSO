import marshal, zlib, base64

source = '''
def greet(name):
    return f"Welcome, {name}! Secrets are protected."
print(greet("VSO User"))
'''

code = compile(source, '<make_vso_core>', 'exec')
marshaled = marshal.dumps(code)
compressed = zlib.compress(marshaled, 9)
encoded = base64.b85encode(compressed).decode('ascii')

print("Encoded length:", len(encoded))

# Simulate loader
restored_code = marshal.loads(zlib.decompress(base64.b85decode(encoded)))
exec(restored_code, globals())
