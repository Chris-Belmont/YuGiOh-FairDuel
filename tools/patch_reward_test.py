from pathlib import Path
import hashlib
import struct

source = Path("modified/SLUS_014.11.reserve-test")
output = Path("modified/SLUS_014.11.reward-test")
code = Path("analysis/reward_test.bin").read_bytes()

data = bytearray(source.read_bytes())

expected = (
    "28cf5b58e966f5dc5376666aecd1b143b"
    "435ddd21411ebd2836cad61d0add50f"
)

assert hashlib.sha256(data).hexdigest() == expected
assert len(code) == 184

def offset(address):
    return address - 0x80010000 + 0x800

def jal(address):
    return 0x0C000000 | ((address >> 2) & 0x03FFFFFF)

def read_word(address):
    return struct.unpack_from("<I", data, offset(address))[0]

# Validar os pontos originais de integracao
assert read_word(0x80021C60) == jal(0x80021810)
assert read_word(0x80021F14) == jal(0x80012A98)

# Validar os pontos de entrada do novo codigo
assert struct.unpack_from("<I", code, 0x00)[0] == 0x27BDFFE8
assert struct.unpack_from("<I", code, 0x50)[0] == 0x03E00008
assert struct.unpack_from("<I", code, 0x58)[0] == 0x27BDFFE0

# Inserir as novas rotinas
start = offset(0x80012A98)
data[start:start + len(code)] = code

# Redirecionar o sorteio
struct.pack_into(
    "<I", data,
    offset(0x80021C60),
    jal(0x80012AF0)
)

# A chamada de entrega ja aponta para 0x80012A98

assert len(data) == source.stat().st_size

output.write_bytes(data)

print("===== FAIR DUEL REWARD TEST =====")
print("Codigo inserido:", len(code), "bytes")
print("Sorteio:", hex(0x80012AF0))
print("Entrega:", hex(0x80012A98))
print("Arquivo:", output)
print("Tamanho:", len(data))
print("SHA256:", hashlib.sha256(data).hexdigest())
