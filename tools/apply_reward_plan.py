from pathlib import Path
import hashlib
import struct
import json

ORIGINAL = Path("extracted/DATA/WA_MRG.MRG")
SOURCE = Path("modified/WA_MRG.MRG")
OUTPUT = Path("modified/WA_MRG.rewards-test.MRG")
PLAN = Path("analysis/reward_plan.json")

original = ORIGINAL.read_bytes()
source = SOURCE.read_bytes()
data = bytearray(source)

def sha256(data):
    return hashlib.sha256(data).hexdigest()

assert sha256(original) == (
    "2026d85d3f224e04afc74e6fde7093819"
    "5048883192fe845ffcadb8b286cc3f4"
)

assert sha256(source) == (
    "86a2e726dcb87372d35ea99c12d00a548"
    "a324dcd3cc59b833cf981a35e3cad00"
)

assert len(original) == len(source) == 37748736

plan = json.loads(PLAN.read_text())

assert plan["version"] == "fairduel-reward-plan-v1"
assert plan["wa_sha256"] == sha256(original)
assert plan["exe_sha256"] == sha256(
    Path("extracted/SLUS_014.11").read_bytes()
)

N = 722
BASE = 0xE9B000
STRIDE = 0x1800

TABLE = struct.Struct("<722H")

coverage = set()
campaign_coverage = set()

core = set(range(9, 19)) | set(range(21, 31))

regions = []
tables_written = 0

print("===== FAIR DUEL PROGRESSION UPDATE =====")

for d in range(1, 40):

    base = BASE + (d-1)*STRIDE
    weights = plan["tables"][str(d)]

    assert len(weights) == N
    assert all(type(w) is int for w in weights)
    assert all(0 <= w <= 2048 for w in weights)
    assert sum(weights) == 2048

    # Preservar o deck original da CPU.
    assert source[base:base+TABLE.size] == \
           original[base:base+TABLE.size]

    encoded = TABLE.pack(*weights)

    for offset in (0x5B4, 0xB68, 0x111C):

        pos = base + offset

        previous = TABLE.unpack_from(original, pos)

        assert sum(previous) == 2048

        assert source[pos:pos+TABLE.size] == \
               original[pos:pos+TABLE.size]

        # Nenhum drop original pode desaparecer.
        assert all(
            old == 0 or new > 0
            for old, new in zip(previous, weights)
        )

        data[pos:pos+TABLE.size] = encoded

        regions.append((pos, TABLE.size))
        tables_written += 1

    cards = {
        i+1 for i, w in enumerate(weights)
        if w > 0
    }

    coverage.update(cards)

    if d in core:
        campaign_coverage.update(cards)

    print(
        f"[OK] Duelista {d:02d}: "
        f"{len(cards)} cartas"
    )

# Verificar todas as tabelas sem fusoes.

FUSION_OFFSETS = [
    0xB87800,
    0xBFD000,
    0xC72800,
    0xCE8000,
    0xD5D800,
    0xDD3000,
    0xE48800,
]

fixes = 0

for pos in FUSION_OFFSETS:

    pointers = TABLE.unpack_from(data, pos+2)

    assert not any(pointers[:-1])

    if pointers[-1]:
        struct.pack_into("<H", data, pos+N*2, 0)
        regions.append((pos+N*2, 2))
        fixes += 1

    assert not any(TABLE.unpack_from(data, pos+2))

assert tables_written == 117
assert coverage == set(range(1, N+1))
assert campaign_coverage == set(range(1, N+1))

# Verificar que nenhuma outra regiao foi alterada.

restored = bytearray(data)

for pos, size in regions:
    restored[pos:pos+size] = source[pos:pos+size]

assert restored == source
assert len(data) == len(source)

changed_sectors = sum(
    source[i:i+2048] != data[i:i+2048]
    for i in range(0, len(source), 2048)
)

if OUTPUT.exists():
    assert OUTPUT.read_bytes() == data, \
        "Arquivo de saida ja existe com dados diferentes"
else:
    OUTPUT.write_bytes(data)

print("\n===== VALIDACAO FINAL =====")
print("Tabelas de recompensa:", tables_written)
print("Cartas disponiveis:", len(coverage))
print("Cobertura dos duelistas principais:",
      len(campaign_coverage))
print("Decks originais: PRESERVADOS")
print("Tabelas sem fusao: 7/7")
print("Ponteiros adicionais corrigidos:", fixes)
print("Setores modificados:", changed_sectors)
print("Tamanho:", len(data))
print("SHA256:", sha256(data))
print("Arquivo:", OUTPUT)
print("Versoes anteriores preservadas.")
