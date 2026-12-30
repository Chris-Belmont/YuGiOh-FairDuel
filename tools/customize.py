"""Fair Duel customization tool - MIT License."""

import argparse
import hashlib
import json
import shutil
import struct
from pathlib import Path

BETA_SHA256 = (
    "05253e0ee169514a52b54fe10e5819f64"
    "8a0796ff9a7d7275283600b87892161"
)

RAW = 2352
DATA = 2048
EXE_LBA = 24
IMAGE_SIZE = 517872768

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


def sha256_file(path):
    h = hashlib.sha256()

    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)

    return h.hexdigest()


def edc(data):
    value = 0

    for b in data:
        value = (value >> 8) ^ edc_lut[
            (value ^ b) & 255
        ]

    return value


def ecc(src, major, minor, mult, inc):
    size = major * minor
    out = bytearray(major * 2)

    for m in range(major):
        index = (m >> 1) * mult + (m & 1)
        a = b = 0

        for _ in range(minor):
            value = src[index]
            index = (index + inc) % size
            a ^= value
            b ^= value
            a = ecc_f[a]

        a = ecc_b[ecc_f[a] ^ b]
        out[m] = a
        out[m + major] = a ^ b

    return out


def rebuild(sector):
    s = bytearray(sector)

    if len(s) != RAW or s[15] != 2:
        raise ValueError("Invalid sector")

    if s[18] & 0x20 or s[16:20] != s[20:24]:
        raise ValueError("Invalid Mode 2 Form 1 sector")

    struct.pack_into("<I", s, 2072, edc(s[16:2072]))

    header = s[12:16]
    s[12:16] = bytes(4)

    s[2076:2248] = ecc(
        s[12:2076], 86, 24, 2, 86
    )

    s[2248:2352] = ecc(
        s[12:2248], 52, 43, 86, 88
    )

    s[12:16] = header

    return s


def checked_int(value, low, high, name):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"Invalid {name}: {value}")

    return value


def main():
    parser = argparse.ArgumentParser(
        description="Create a custom Fair Duel variant"
    )

    parser.add_argument("base", type=Path)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    if not args.dry_run and args.output is None:
        parser.error("--output is required unless using --dry-run")

    base = args.base

    if base.stat().st_size != IMAGE_SIZE:
        raise ValueError("Unexpected image size")

    if sha256_file(base) != BETA_SHA256:
        raise ValueError("Official beta image required")

    config = json.loads(args.config.read_text())

    if set(config) != {
        "cpu_hand_size", "duelist_overrides", "star_chips"
    }:
        raise ValueError("Invalid configuration keys")

    hand = checked_int(
        config["cpu_hand_size"], 5, 20, "CPU hand size"
    )

    overrides = config["duelist_overrides"]

    if not isinstance(overrides, dict):
        raise ValueError("Invalid duelists configuration")

    for key, value in overrides.items():
        if not key.isdecimal() or not 1 <= int(key) <= 39:
            raise ValueError(f"Invalid duelist ID: {key}")

        if str(int(key)) != key:
            raise ValueError(f"Invalid duelist key: {key}")

        checked_int(value, 5, 20, f"duelist {key}")

    chips = config["star_chips"]

    if set(chips) != set("DCBAS"):
        raise ValueError("Invalid rank configuration")

    changes = {}

    def add(offset, expected, value):
        lba = EXE_LBA + offset // DATA
        pos = 24 + offset % DATA

        changes.setdefault(lba, []).append(
            (pos, expected, value)
        )

    for duelist in range(1, 40):
        value = overrides.get(str(duelist), hand)

        add(0x81FF0 + duelist * 9, 5, value)

    defaults = [10, 25, 50, 75, 100]

    for i, rank in enumerate("DCBAS"):
        value = checked_int(
            chips[rank], 0, 255, f"rank {rank}"
        )

        add(0xEF021 + i, defaults[i], value)

    patches = []

    with base.open("rb") as disc:
        for lba, entries in sorted(changes.items()):
            disc.seek(lba * RAW)

            original = disc.read(RAW)

            if rebuild(original) != original:
                raise ValueError(f"Invalid sector EDC/ECC: {lba}")

            sector = bytearray(original)

            for pos, expected, value in entries:
                if sector[pos] != expected:
                    raise ValueError(f"Unexpected byte: LBA {lba}")

                sector[pos] = value

            if sector != original:
                patches.append((lba, rebuild(sector)))

    print("[OK] Official beta verified")
    print("Affected sectors:", len(patches))

    for lba, _ in patches:
        print("LBA:", lba)

    if args.dry_run:
        print("[OK] Dry run completed. No files changed.")
        return

    output = args.output
    cue = output.with_suffix(".cue")

    if output.suffix.lower() != ".bin":
        raise ValueError("Output must have a .bin extension")

    if '"' in output.name or "\n" in output.name:
        raise ValueError("Invalid output filename")

    if output.exists() or cue.exists():
        raise FileExistsError("Output files already exist")

    output.parent.mkdir(parents=True, exist_ok=True)

    created = []

    try:
        with output.open("xb") as dst:
            created.append(output)

            with base.open("rb") as src:
                shutil.copyfileobj(src, dst, 1024 * 1024)

        with output.open("r+b") as disc:
            for lba, sector in patches:
                disc.seek(lba * RAW)
                disc.write(sector)

            for lba, sector in patches:
                disc.seek(lba * RAW)

                if disc.read(RAW) != sector:
                    raise IOError("Sector verification failed")

        if output.stat().st_size != IMAGE_SIZE:
            raise IOError("Unexpected output size")

        with cue.open("x", encoding="utf-8") as f:
            created.append(cue)

            f.write(
                f'FILE "{output.name}" BINARY\n'
                '  TRACK 01 MODE2/2352\n'
                '    INDEX 01 00:00:00\n'
            )

    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        raise

    print("[OK] Custom image created")
    print("BIN:", output)
    print("CUE:", cue)
    print("SHA256:", sha256_file(output))
    print("Official image preserved")


if __name__ == "__main__":
    main()
