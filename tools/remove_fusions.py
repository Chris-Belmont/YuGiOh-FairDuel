from pathlib import Path
import hashlib

PROJECT = Path.home() / "Projetos/YuGiOh-FairDuel"

SOURCE = PROJECT / "extracted/DATA/WA_MRG.MRG"
OUTPUT = PROJECT / "modified/WA_MRG.MRG"

OFFSETS = [
    0xB87800,
    0xBFD000,
    0xC72800,
    0xCE8000,
    0xD5D800,
    0xDD3000,
    0xE48800,
]

EXPECTED_HASH = (
    "e3dcb2f0846a31915cc54a6cbfb3d83bb"
    "8b4e6fd05f88245f39e192cca1947d1"
)

TABLE_SIZE = 0x10000
CARD_COUNT = 722
POINTER_SIZE = CARD_COUNT * 2

original = SOURCE.read_bytes()
modified = bytearray(original)

print("=== FAIR DUEL v0.0.1 - NO FUSION ===")

# Validar todas as tabelas antes de modificar
for offset in OFFSETS:
    table = original[offset:offset + TABLE_SIZE]
    digest = hashlib.sha256(table).hexdigest()

    if digest != EXPECTED_HASH:
        raise SystemExit(
            f"ERRO: tabela inesperada em 0x{offset:X}"
        )

print("[OK] Todas as tabelas foram validadas.")

# Zerar somente os ponteiros das receitas
for index, offset in enumerate(OFFSETS, 1):
    start = offset + 2
    end = start + POINTER_SIZE

    modified[start:end] = bytes(POINTER_SIZE)

    print(f"[OK] Tabela {index}: ponteiros zerados")

# Verificar tamanho e contar bytes alterados
assert len(original) == len(modified)

changed = sum(
    a != b for a, b in zip(original, modified)
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_bytes(modified)

print("\n=== RESULTADO ===")
print(f"Tamanho original: {len(original)} bytes")
print(f"Tamanho modificado: {len(modified)} bytes")
print(f"Bytes efetivamente alterados: {changed}")
print(f"Arquivo criado: {OUTPUT}")
print("Arquivo original preservado.")
