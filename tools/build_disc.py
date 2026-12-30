from pathlib import Path
import hashlib
import shutil
import struct

PROJECT = Path.home() / "Projetos/YuGiOh-FairDuel"
GAME = PROJECT / "Yu-Gi-Oh! Forbidden Memories (USA)"

SOURCE = GAME / "Yu-Gi-Oh! Forbidden Memories (USA).bin"
ORIGINAL = PROJECT / "extracted/DATA/WA_MRG.MRG"
MODIFIED = PROJECT / "modified/WA_MRG.MRG"

OUTPUT = PROJECT / "modified/FairDuel-v0.0.1.bin"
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


print("=== FAIR DUEL - BUILD v0.0.1 ===")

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
