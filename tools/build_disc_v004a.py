from pathlib import Path
import hashlib
import shutil
import struct

PROJECT = Path.home() / "Projetos/YuGiOh-FairDuel"
GAME = PROJECT / "Yu-Gi-Oh! Forbidden Memories (USA)"

SOURCE = PROJECT / "modified/FairDuel-v0.0.3a-chips-test.bin"
ORIGINAL = PROJECT / "modified/WA_MRG.MRG"
MODIFIED = PROJECT / "modified/WA_MRG.rewards-test.MRG"

OUTPUT = PROJECT / "modified/FairDuel-v0.0.4a-rewards-test.bin"
CUE = OUTPUT.with_suffix(".cue")

START_LBA = 10102
RAW_SIZE = 2352
DATA_SIZE = 2048

# Tabelas de calculo EDC/ECC
edc_lut = []
ecc_f = [0] * 256
ecc_b = [0] * 256

for i in range(256):
    j = (i << 1) ^ (0x11D if i & 0x80 else 0)
    ecc_f[i] = j
    ecc_b[i ^ j] = i

    edc = i
    for _ in range(8):
        edc = (edc >> 1) ^ (
            0xD8018001 if edc & 1 else 0
        )
    edc_lut.append(edc)


def compute_edc(data):
    edc = 0
    for value in data:
        edc = (edc >> 8) ^ edc_lut[
            (edc ^ value) & 0xFF
        ]
    return edc


def compute_ecc(src, major_count, minor_count,
                major_mult, minor_inc):
    size = major_count * minor_count
    dest = bytearray(major_count * 2)

    for major in range(major_count):
        index = (major >> 1) * major_mult + (major & 1)
        a = 0
        b = 0

        for _ in range(minor_count):
            value = src[index]
            index = (index + minor_inc) % size

            a ^= value
            b ^= value
            a = ecc_f[a]

        a = ecc_b[ecc_f[a] ^ b]
        dest[major] = a
        dest[major + major_count] = a ^ b

    return dest


def rebuild_sector(sector):
    sector = bytearray(sector)

    if sector[15] != 2 or sector[18] & 0x20:
        raise ValueError("Setor nao e MODE2 Form 1")

    if sector[16:20] != sector[20:24]:
        raise ValueError("Subcabecalho inconsistente")

    # EDC
    edc = compute_edc(sector[16:2072])
    struct.pack_into("<I", sector, 2072, edc)

    # ECC: preservar o cabecalho original
    header = sector[12:16]
    sector[12:16] = bytes(4)

    sector[2076:2248] = compute_ecc(
        sector[12:2076], 86, 24, 2, 86
    )

    sector[2248:2352] = compute_ecc(
        sector[12:2248], 52, 43, 86, 88
    )

    sector[12:16] = header

    return sector



print("===== VERIFICACAO DE INTEGRIDADE =====")

assert SOURCE.is_file()
assert not OUTPUT.exists()
assert not CUE.exists()

assert SOURCE.stat().st_size == 517872768

assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == (
    "86a2e726dcb87372d35ea99c12d00a548"
    "a324dcd3cc59b833cf981a35e3cad00"
)

assert hashlib.sha256(MODIFIED.read_bytes()).hexdigest() == (
    "865465c6d549ab735c3c2d64ee3657d98"
    "fec84cdec1866167ceff38864561a10"
)

def verify_disc_file(lba, size, expected_hash):
    digest = hashlib.sha256()

    with SOURCE.open("rb") as disc:
        disc.seek(lba * RAW_SIZE)

        for _ in range(size // DATA_SIZE):
            sector = disc.read(RAW_SIZE)
            assert len(sector) == RAW_SIZE
            digest.update(sector[24:2072])

    assert digest.hexdigest() == expected_hash, (
        f"Dados divergentes na imagem: LBA {lba}"
    )

    print(f"[OK] LBA {lba}: integridade confirmada")

# Confirmar o executavel da v0.0.3a.
verify_disc_file(
    24,
    1902592,
    "f08333b6bd60520c55e40e5ad3444ae58"
    "f6303665af136758ca8cb9469295bb7"
)

# Confirmar o arquivo original sem fusoes.
verify_disc_file(
    10102,
    37748736,
    "86a2e726dcb87372d35ea99c12d00a548"
    "a324dcd3cc59b833cf981a35e3cad00"
)

assert shutil.disk_usage(OUTPUT.parent).free > (
    SOURCE.stat().st_size + 16777216
)

print("=== FAIR DUEL - BUILD v0.0.4a ===")


old = ORIGINAL.read_bytes()
new = MODIFIED.read_bytes()

assert len(old) == len(new) == 37748736
assert len(old) % DATA_SIZE == 0

changed = []

for offset in range(0, len(old), DATA_SIZE):
    before = old[offset:offset + DATA_SIZE]
    after = new[offset:offset + DATA_SIZE]

    if before != after:
        changed.append((offset, before, after))

assert len(changed) == 117
print(f"Setores a modificar: {len(changed)}")

patches = []

# Validar setores originais antes de criar a imagem
with SOURCE.open("rb") as disc:
    for offset, before, after in changed:
        lba = START_LBA + offset // DATA_SIZE
        position = lba * RAW_SIZE

        disc.seek(position)
        sector = disc.read(RAW_SIZE)

        if len(sector) != RAW_SIZE:
            raise SystemExit(f"Setor incompleto: {lba}")

        if sector[24:2072] != before:
            raise SystemExit(
                f"Dados originais divergentes: LBA {lba}"
            )

        # Validar o algoritmo contra o setor original
        if rebuild_sector(sector) != sector:
            raise SystemExit(
                f"EDC/ECC original divergente: LBA {lba}"
            )

        patched = bytearray(sector)
        patched[24:2072] = after
        patched = rebuild_sector(patched)

        patches.append((position, patched))
        print(f"[OK] LBA {lba} validado")

print("[OK] Todos os setores originais validados.")

# Criar copia de trabalho
shutil.copyfile(SOURCE, OUTPUT)

with OUTPUT.open("r+b") as disc:
    for position, sector in patches:
        disc.seek(position)
        disc.write(sector)

# Conferir setores gravados
with OUTPUT.open("rb") as disc:
    for position, sector in patches:
        disc.seek(position)
        assert disc.read(RAW_SIZE) == sector

assert SOURCE.stat().st_size == OUTPUT.stat().st_size

CUE.write_text(
    f'FILE "{OUTPUT.name}" BINARY\n'
    '  TRACK 01 MODE2/2352\n'
    '    INDEX 01 00:00:00\n',
    encoding="ascii"
)

print("\n=== BUILD CONCLUIDO ===")
print(f"BIN: {OUTPUT}")
print(f"CUE: {CUE}")
print(f"Setores modificados: {len(patches)}")
print("Imagem original preservada.")
