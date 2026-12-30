from pathlib import Path
import hashlib

SOURCE = Path("modified/SLUS_014.11.chips-test")
OUTPUT = Path("modified/SLUS_014.11.fair-hand-test")

EXPECTED_HASH = (
    "f08333b6bd60520c55e40e5ad3444ae58"
    "f6303665af136758ca8cb9469295bb7"
)

EXPECTED_HANDS = [
    5, 5, 5, 5, 5, 5,
    10, 20,
    8, 8, 10, 12, 12, 14,
    16, 16, 16, 12, 10, 10,
    14, 16, 14, 16, 14, 16,
    14, 16, 14, 16,
    16, 18,
    20, 20, 20, 20, 20, 20,
    15
]

original = SOURCE.read_bytes()

assert hashlib.sha256(original).hexdigest() == EXPECTED_HASH
assert len(EXPECTED_HANDS) == 39

data = bytearray(original)

START = 0x81FF9
STRIDE = 9

changes = set()

print("===== FAIR DUEL - FAIR HAND =====")

for i, expected in enumerate(EXPECTED_HANDS):

    pos = START + i * STRIDE

    assert data[pos] == expected, (
        f"Valor inesperado no duelista {i+1}"
    )

    if expected != 5:
        data[pos] = 5
        changes.add(pos)

    print(
        f"Duelista {i+1:02d}: "
        f"{expected:2d} -> {data[pos]:2d}"
    )

actual_changes = {
    i for i, (a, b) in enumerate(zip(original, data))
    if a != b
}

assert len(data) == len(original)
assert actual_changes == changes
assert len(changes) == 33

sectors = {
    24 + pos // 2048
    for pos in changes
}

assert sectors == {284}

OUTPUT.write_bytes(data)

print("\n===== VALIDACAO FINAL =====")
print("Duelistas:", len(EXPECTED_HANDS))
print("Tamanho da mao: 5")
print("Bytes modificados:", len(changes))
print("Setores afetados:", sorted(sectors))
print("Tamanho:", len(data))
print("SHA256:", hashlib.sha256(data).hexdigest())
print("Arquivo:", OUTPUT)
print("Executavel anterior preservado.")
