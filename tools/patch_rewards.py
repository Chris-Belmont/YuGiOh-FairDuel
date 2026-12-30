from pathlib import Path
import hashlib
import struct

PROJECT = Path.home() / "Projetos/YuGiOh-FairDuel"

SOURCE = PROJECT / "extracted/SLUS_014.11"
OUTPUT = PROJECT / "modified/SLUS_014.11"

EXPECTED = (
    "84a54ed74f3d0edd6d81380839f7e4ef5"
    "bfb21ecea18be9a062bd6bfa5a45c88"
)

data = bytearray(SOURCE.read_bytes())

assert hashlib.sha256(data).hexdigest() == EXPECTED, \
    "Executavel original incorreto"

BASE = 0x80010000
HEADER = 0x800

def patch(address, words):
    offset = address - BASE + HEADER

    for i, word in enumerate(words):
        struct.pack_into("<I", data, offset + i * 4, word)

    print(f"Patch: 0x{address:08X} - {len(words)*4} bytes")

def jal(address):
    return 0x0C000000 | ((address >> 2) & 0x03FFFFFF)

def jump(address):
    return 0x08000000 | ((address >> 2) & 0x03FFFFFF)

# Preserva a inicializacao da variavel de controle.
patch(0x80012A78, [
    0x3C088009,
    0x8D0906E0,
    0x00000000,
    0x15200002,
    0x24090001,
    0xAD0906E0,
    0x03E00008,
    0x00000000,
])

# Entrega a primeira carta e seleciona a tabela original.
patch(0x80012A98, [
    0x27BDFFE0,
    0xAFBF001C,
    0xAFB00018,
    0xAFB10014,
    jal(0x80021894),
    0x00000000,
    0x8F8302E0,
    0x00000000,
    0x90620039,
    0x90630038,
    0x0002102B,
    0x2C630003,
    0x00028840,
    0x10600002,
    0x24100004,
    0x24110001,
    jump(0x80012AF0),
    0x00000000,
])

# Preserva a entrada da funcao de destrutores.
patch(0x80012AE8, [
    0x03E00008,
    0x00000000,
])

# Realiza quatro sorteios adicionais.
patch(0x80012AF0, [
    jal(0x80021810),
    0x02202021,
    0x10400003,
    0x00402021,
    jal(0x80021894),
    0x00000000,
    0x2610FFFF,
    0x1600FFF8,
    0x00000000,
    0x8FBF001C,
    0x8FB00018,
    0x8FB10014,
    0x03E00008,
    0x27BD0020,
])

# Redireciona a entrega original.
offset = 0x80021F14 - BASE + HEADER

assert struct.unpack_from("<I", data, offset)[0] \
    == 0x0C008625

patch(0x80021F14, [
    jal(0x80012A98),
])

assert len(data) == SOURCE.stat().st_size

OUTPUT.write_bytes(data)

print()
print("===== PATCH CONCLUIDO =====")
print("Arquivo:", OUTPUT)
print("Tamanho:", len(data))
print("SHA256:", hashlib.sha256(data).hexdigest())
