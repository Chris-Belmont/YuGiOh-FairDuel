from pathlib import Path
import hashlib
import struct

PROJECT = Path.home() / "Projetos/YuGiOh-FairDuel"

SOURCE = PROJECT / "modified/SLUS_014.11"
OUTPUT = PROJECT / "modified/SLUS_014.11.reserve-test"

EXPECTED = (
    "6fbde699ee51cf47fe51d86068b7ac82f"
    "dbf63bdeca4313a259ff87260c0d13d"
)

data = bytearray(SOURCE.read_bytes())

assert hashlib.sha256(data).hexdigest() == EXPECTED, \
    "Executavel v0.0.2a incorreto"

BASE = 0x80010000
HEADER = 0x800

patches = [
    (0x800129E4, 0x2463E728, 0x2463E828),
    (0x80012A18, 0x2484E728, 0x2484E828),
]

for address, original, modified in patches:
    offset = address - BASE + HEADER

    current = struct.unpack_from("<I", data, offset)[0]

    assert current == original, \
        f"Instrucao inesperada em 0x{address:08X}"

    struct.pack_into("<I", data, offset, modified)

    print(
        f"0x{address:08X}: "
        f"{original:08X} -> {modified:08X}"
    )

assert len(data) == SOURCE.stat().st_size

OUTPUT.write_bytes(data)

print("\n===== RESERVA EXPERIMENTAL =====")
print("Inicio: 0x800FE728")
print("Final:  0x800FE827")
print("Tamanho: 256 bytes")
print("Novo heap: 0x800FE828")

print("\n===== EXECUTAVEL GERADO =====")
print("Arquivo:", OUTPUT)
print("Tamanho:", len(data))
print("SHA256:", hashlib.sha256(data).hexdigest())
