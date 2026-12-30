from pathlib import Path
import hashlib

SOURCE = Path("modified/SLUS_014.11.fair-hand-test")
OUTPUT = Path("modified/SLUS_014.11.beta")

EXPECTED = (
    "01e2f8e15330f4ba1c7b40065a63d782f"
    "057b677ba7f9ebe4adfacc0f9700e50"
)

original = SOURCE.read_bytes()

assert hashlib.sha256(original).hexdigest() == EXPECTED

data = bytearray(original)

OFFSET = 0xEEF28
SIGNATURE = b"sol&cris"

assert len(SIGNATURE) == 8
assert data[OFFSET:OFFSET+8] == bytes(8)

data[OFFSET:OFFSET+8] = SIGNATURE

changes = [
    i for i, (a, b) in enumerate(zip(original, data))
    if a != b
]

assert changes == list(range(OFFSET, OFFSET+8))
assert len(original) == len(data)
assert not OUTPUT.exists(), "Arquivo de destino ja existe"

OUTPUT.write_bytes(data)

print("===== FAIR DUEL v1.0.0-beta =====")
print("Assinatura:", SIGNATURE.decode("ascii"))
print(f"Offset: 0x{OFFSET:08X}")
print("Bytes modificados:", len(changes))
print("Tamanho:", len(data))
print("SHA256:", hashlib.sha256(data).hexdigest())
print("Arquivo:", OUTPUT)
print("Executavel anterior preservado.")
