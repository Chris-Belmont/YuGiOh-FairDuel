from pathlib import Path
import struct
import hashlib

PROJECT = Path.home() / "Projetos/YuGiOh-FairDuel"
FILE = PROJECT / "extracted/DATA/WA_MRG.MRG"

OFFSETS = [
    0xB87800,
    0xBFD000,
    0xC72800,
    0xCE8000,
    0xD5D800,
    0xDD3000,
    0xE48800,
]

TABLE_SIZE = 0x10000
CARD_COUNT = 722

data = FILE.read_bytes()
hashes = []

print("=== FAIR DUEL - ANALISE DE FUSOES ===")
print(f"Arquivo: {FILE.name}")
print(f"Tamanho: {len(data)} bytes")

for index, offset in enumerate(OFFSETS, 1):
    table = data[offset:offset + TABLE_SIZE]

    assert len(table) == TABLE_SIZE

    pointers = struct.unpack_from(
        "<722H", table, 2
    )

    total_fusions = 0
    active_cards = 0
    invalid = 0

    for pointer in pointers:
        if pointer == 0:
            continue

        if pointer < 1446 or pointer >= TABLE_SIZE:
            invalid += 1
            continue

        count = table[pointer]
        header = 1

        if count == 0:
            if pointer + 1 >= TABLE_SIZE:
                invalid += 1
                continue
            count = 511 - table[pointer + 1]
            header = 2

        end = pointer + header + ((count + 1) // 2) * 5

        if end > TABLE_SIZE:
            invalid += 1
            continue

        active_cards += 1
        total_fusions += count

    digest = hashlib.sha256(table).hexdigest()
    hashes.append(digest)

    print(f"\n--- Tabela {index} ---")
    print(f"Offset: 0x{offset:08X}")
    print(f"Cartas com receitas: {active_cards}")
    print(f"Total de receitas: {total_fusions}")
    print(f"Entradas invalidas: {invalid}")
    print(f"SHA256: {digest}")

print("\n=== RESULTADO ===")
print(f"Tabelas encontradas: {len(hashes)}")
print(f"Tabelas distintas: {len(set(hashes))}")
print("Copias identicas:", "SIM" if len(set(hashes)) == 1 else "NAO")
print("Nenhum arquivo do jogo foi modificado.")
