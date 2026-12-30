from pathlib import Path
import hashlib
import shutil
import struct

PROJECT = Path.home() / "Projetos/YuGiOh-FairDuel"

SOURCE = PROJECT / "modified/FairDuel-v0.0.5a-fair-hand-test.bin"
OUTPUT = PROJECT / "modified/FairDuel-v1.0.0-beta.bin"

ORIGINAL = PROJECT / "modified/SLUS_014.11.fair-hand-test"
MODIFIED = PROJECT / "modified/SLUS_014.11.beta"

START_LBA = 24
RAW_SIZE = 2352
DATA_SIZE = 2048

# Algoritmos EDC/ECC ja validados na v0.0.1.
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
        edc = (
            (edc >> 8)
            ^ edc_lut[(edc ^ value) & 0xFF]
        )

    return edc

def compute_ecc(src, major_count, minor_count,
                major_mult, minor_inc):

    size = major_count * minor_count
    dest = bytearray(major_count * 2)

    for major in range(major_count):
        index = (
            (major >> 1) * major_mult
            + (major & 1)
        )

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

    assert sector[15] == 2
    assert not sector[18] & 0x20
    assert sector[16:20] == sector[20:24]

    struct.pack_into(
        "<I", sector, 2072,
        compute_edc(sector[16:2072])
    )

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

print("===== FAIR DUEL v1.0.0-beta =====")

old = ORIGINAL.read_bytes()
new = MODIFIED.read_bytes()

assert hashlib.sha256(old).hexdigest() == '01e2f8e15330f4ba1c7b40065a63d782f057b677ba7f9ebe4adfacc0f9700e50'

assert hashlib.sha256(new).hexdigest() == 'e03f43d23719e0ab0934e4b2b82fea045991095db8bf3a172d3500361591f081'

assert len(old) == len(new)
assert len(old) % DATA_SIZE == 0
assert SOURCE.is_file()
assert not OUTPUT.exists()
assert not OUTPUT.with_suffix(".cue").exists()

def disc_hash(lba, size):
    assert size % DATA_SIZE == 0
    h = hashlib.sha256()

    with SOURCE.open("rb") as disc:
        disc.seek(lba * RAW_SIZE)

        for _ in range(size // DATA_SIZE):
            sector = disc.read(RAW_SIZE)

            assert len(sector) == RAW_SIZE
            assert sector[15] == 2
            assert not sector[18] & 0x20

            h.update(sector[24:2072])

    return h.hexdigest()

assert disc_hash(24, len(old)) == hashlib.sha256(old).hexdigest()

assert disc_hash(10102, 37748736) == (
    "865465c6d549ab735c3c2d64ee3657d98"
    "fec84cdec1866167ceff38864561a10"
)

print("[OK] Executavel e recompensas validados.")


patches = []

with SOURCE.open("rb") as disc:

    for offset in range(0, len(old), DATA_SIZE):

        before = old[offset:offset + DATA_SIZE]
        after = new[offset:offset + DATA_SIZE]

        if before == after:
            continue

        lba = START_LBA + offset // DATA_SIZE
        position = lba * RAW_SIZE

        disc.seek(position)
        sector = disc.read(RAW_SIZE)

        assert len(sector) == RAW_SIZE
        assert sector[24:2072] == before
        assert rebuild_sector(sector) == sector

        patched = bytearray(sector)
        patched[24:2072] = after
        patched = rebuild_sector(patched)

        patches.append((position, patched))

        print(f"Setor LBA {lba}: validado")

assert len(patches) == 1
assert patches[0][0] == 501 * RAW_SIZE

print("Construindo Fair Duel v1.0.0-beta...")

shutil.copyfile(SOURCE, OUTPUT)

with OUTPUT.open("r+b") as disc:
    for position, sector in patches:
        disc.seek(position)
        disc.write(sector)

    for position, sector in patches:
        disc.seek(position)
        assert disc.read(RAW_SIZE) == sector

assert OUTPUT.stat().st_size == SOURCE.stat().st_size

cue = OUTPUT.with_suffix(".cue")

cue.write_text(
    f'FILE "{OUTPUT.name}" BINARY\n'
    '  TRACK 01 MODE2/2352\n'
    '    INDEX 01 00:00:00\n'
)

print()
print("===== IMAGEM CONCLUIDA =====")
print("BIN:", OUTPUT)
print("CUE:", cue)
print("Setores modificados:", len(patches))
print("Tamanho:", OUTPUT.stat().st_size)
