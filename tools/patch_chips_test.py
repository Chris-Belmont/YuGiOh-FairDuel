from pathlib import Path
import hashlib
import struct

SOURCE = Path("modified/SLUS_014.11.spoils-test")
OUTPUT = Path("modified/SLUS_014.11.chips-test")

data = bytearray(SOURCE.read_bytes())
code = Path("analysis/chips_test.bin").read_bytes()

assert hashlib.sha256(data).hexdigest() == (
    "153bf703eef57754e06566342dcb3050"
    "47597dc366101c832518f91c4e09de75"
)

expected_code = struct.pack(
    "<7I",
    0x3C088010,
    0x2C690006,
    0x11200002,
    0x01034021,
    0x9103E820,
    0x080087B7,
    0x8C8205E0
) + bytes([0, 10, 25, 50, 75, 100, 0, 0])

assert len(code) == 36
assert code == expected_code

def offset(address):
    return address - 0x80010000 + 0x800

def patch(address, expected, replacement):
    pos = offset(address)
    assert struct.unpack_from("<I", data, pos)[0] == expected
    struct.pack_into("<I", data, pos, replacement)

    print(f"[OK] {address:08X}: {replacement:08X}")

# Redirecionar a recompensa monetaria.
patch(0x80021ED4, 0x9043003A, 0x0803FA01)
patch(0x80021ED8, 0x8C8205E0, 0x9043003A)

assert struct.unpack_from(
    "<I", data, offset(0x80021EDC)
)[0] == 0

# Inserir rotina e tabela.
start = offset(0x800FE804)

assert data[start:start+36] == bytes(36)

data[start:start+36] = code

assert len(data) == SOURCE.stat().st_size

OUTPUT.write_bytes(data)

print("\n===== FAIR DUEL v0.0.3a =====")
print("Codigo inserido:", len(code), "bytes")
print("Arquivo:", OUTPUT)
print("SHA256:", hashlib.sha256(data).hexdigest())
print("Executavel anterior preservado.")
