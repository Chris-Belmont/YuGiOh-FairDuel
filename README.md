# Yu-Gi-Oh! Forbidden Memories — Fair Duel

**A fair challenge. Let the heart of the cards decide.**

[Português (Brasil)](README.pt-BR.md)

## About

Fair Duel is an unofficial, fan-made modification of the
North American PlayStation release of Yu-Gi-Oh! Forbidden Memories.

Its goal is not to make the game easy, but to provide a fairer
experience while preserving its original identity and strategy.

## Features

- Monster fusions disabled for both sides.
- Five card rewards per victory.
- Browse rewards using Up and Down on the results screen.
- Rebalanced reward progression.
- All 722 cards available through reward tables.
- Original opponent deck tables preserved.
- Original deck shuffling preserved.
- CPU hand candidate limit reduced to five cards.
- Rebalanced Star Chip rewards.
- Customization tool and development scripts.
- Guardian Star and password reference guides.

## Star Chip rewards

| Rank | Star Chips |
|------|-----------:|
| S | 100 |
| A | 75 |
| B | 50 |
| C | 25 |
| D | 10 |

## Installation

Requires your own compatible disc image:

- Region: USA (NTSC-U)
- Serial: SLUS-01411
- Format: raw BIN, 2352 bytes per sector

Original image SHA256:

    6e22494a45bf50fa2d239cd3819a57163a5f9b91e0365babc3e101509b5c3a7c

Apply the included patch using xdelta3:

    xdelta3 -d -s original.bin patches/FairDuel-v1.0.0-beta.xdelta FairDuel-v1.0.0-beta.bin

Expected patched image SHA256:

    05253e0ee169514a52b54fe10e5819f648a0796ff9a7d7275283600b87892161

Create a CUE file named FairDuel-v1.0.0-beta.cue
with the following contents:

    FILE "FairDuel-v1.0.0-beta.bin" BINARY
      TRACK 01 MODE2/2352
        INDEX 01 00:00:00

Open the CUE file in your emulator.

## Customization

Players and developers are encouraged to create their own
variations of Fair Duel.

The customization tool supports:

- Global CPU hand candidate limits.
- Individual opponent overrides.
- Star Chip rewards for each rank.
- Configuration through JSON files.

Example:

    python3 tools/customize.py FairDuel-v1.0.0-beta.bin --config config/challenge-example.json --output FairDuel-custom.bin

The official image is preserved.

## Reference guides

- [Guardian Stars](guides/Guardian-Stars.png)
- [Card Passwords](guides/Passwords.png)

## Development

Development scripts are included for educational purposes
and further community development.

## Beta status

The modification has been tested in DuckStation.

Full campaign completion and physical console compatibility
have not yet been independently verified.

The complete elimination of CPU access to hidden information
has not been conclusively demonstrated.

Back up your memory cards before testing.
Save state compatibility between different versions is not guaranteed.

## Credits

- Cristóvão Belmonte (Cris) — Project creator, design,
  balancing and gameplay testing.
- Sol (ChatGPT) — Technical collaboration, reverse engineering
  assistance, programming, documentation and reference guides.

## License

The original tools and code developed for Fair Duel
are released under the MIT License.

No original game images, BIOS files or executable files
are distributed with this project.

Yu-Gi-Oh! and Forbidden Memories belong to their respective owners.

This is a fan-made project and is not affiliated with Konami.

---

**sol&cris — 2026**

From fans, for fans.
