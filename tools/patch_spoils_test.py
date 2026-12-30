from pathlib import Path
import hashlib
import struct

SOURCE = Path("modified/SLUS_014.11.reward-test")
OUTPUT = Path("modified/SLUS_014.11.spoils-test")

data = bytearray(SOURCE.read_bytes())
code = Path("analysis/spoils_test.bin").read_bytes()

assert hashlib.sha256(data).hexdigest() == (
    "7e3fb04d2a499f3028cb73224a944021a9"
    "dd2e955f03625fbc8eb9cc249231df"
)

assert hashlib.sha256(code).hexdigest() == (
    "ec1037f0003e0c39be04d9f009161c001"
    "d870d250a2427f5499a282e5bec54c0"
)

assert len(code) == 196

def offset(address):
    return address - 0x80010000 + 0x800

def patch(address, expected, replacement):
    pos = offset(address)
    current = struct.unpack_from("<I", data, pos)[0]

    assert current == expected, (
        f"Instrucao inesperada em {address:08X}"
    )

    struct.pack_into("<I", data, pos, replacement)

    print(
        f"[OK] {address:08X}: "
        f"{expected:08X} -> {replacement:08X}"
    )

# Preservar o novo codigo durante a inicializacao.
patch(0x800129E4, 0x2463E828, 0x2463E740)

# Reiniciar a selecao antes do sorteio.
patch(0x80021C60, 0x0C004ABC, 0x0C03F9D0)

# Integrar a navegacao das recompensas.
patch(0x8002206C, 0x3C02800A, 0x0803F9D3)
patch(0x80022070, 0x9442B398, 0x00000000)

# Inserir o codigo na memoria reservada.
start = offset(0x800FE740)
capacity = 232

assert len(code) <= capacity
assert data[start:start + capacity] == bytes(capacity)

data[start:start + len(code)] = code

assert len(data) == SOURCE.stat().st_size

OUTPUT.write_bytes(data)

print("\n===== FAIR DUEL SPOILS TEST =====")
print("Codigo inserido:", len(code), "bytes")
print("Espaco restante:", capacity - len(code), "bytes")
print("Arquivo:", OUTPUT)
print("SHA256:", hashlib.sha256(data).hexdigest())
