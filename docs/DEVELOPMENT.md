# Fair Duel — Technical Documentation

[Português (Brasil)](DEVELOPMENT.pt-BR.md)

## Target platform

- Sony PlayStation
- NTSC-U / USA
- Serial: SLUS-01411

## Development tools

- Python 3
- GNU MIPS Binutils
- DuckStation debugger
- xdelta3
- Git
- Linux

## Technical implementation

### Monster fusions

Seven fusion tables in WA_MRG.MRG were modified.

The original fusion lookup pointers were cleared
to disable monster fusion recipes.

The original opponent deck tables were preserved.

### Card rewards

The reward routine was extended to draw five cards
using the original weighted selection mechanism.

The selected rewards are stored before the results
screen is displayed.

The player can browse the rewards using Up and Down.
The rewards are delivered to the inventory through
the original delivery routine.

### Reward progression

117 reward tables across 39 duelists were rebalanced.

Each table contains 722 entries and has a total
probability weight of 2048.

All 722 cards are available through reward tables.

The progression was designed to compensate for
the removal of monster fusions.

### CPU behavior

The hand candidate limit was reduced to five cards
for all 39 duelists.

The remaining opponent parameters and original
decision-making routines were preserved.

The original deck preparation and shuffling routines
were not replaced.

Further investigation is required before claiming
that all forms of hidden-information access are removed.

### Star Chips

The monetary rewards were adjusted:

- S: 100
- A: 75
- B: 50
- C: 25
- D: 10

The original rank classification system was preserved.

### Memory management

A 256-byte memory region was reserved for custom
data and additional MIPS routines.

The heap start was adjusted accordingly.

### Project signature

Signature: sol&cris

Executable file offset: 0x000EEF28

The signature is stored in the executable on disk.

## Disc image construction

The game uses raw 2352-byte sectors.

Modified Mode 2 Form 1 sectors have their EDC
and ECC values recalculated.

The original disc image is preserved.

## Customization

The customization tool accepts JSON configurations.

See:

- config/default.json
- config/challenge-example.json

Supported parameters:

- cpu_hand_size
- duelist_overrides
- star_chips

Use --dry-run to inspect changes without writing an image.

The default configuration was verified to produce
zero modified sectors.

The challenge example was verified to modify only
the intended eight data bytes across two sectors.

## Development scripts

The tools directory includes the original development
scripts and experimental versions.

Some scripts require locally extracted game files
and intermediate builds in the original directory layout.

They are not yet a standalone automated build system.

No proprietary game files are included.

## Validation

- Original-to-beta xdelta reconstruction: byte-identical.
- Five-card reward delivery: gameplay tested.
- Reward navigation: gameplay tested.
- Memory Card persistence: gameplay tested.
- Same-version save state restoration: tested.
- Star Chip rewards S, A, B and C: gameplay tested.
- Rank D reward: individual gameplay validation pending.
- CPU behavior: preliminary gameplay and debugger tests.
- Full campaign validation: pending.
- Physical console validation: pending.

## Contributors

Cristovao Belmonte (Cris) and Sol (ChatGPT).

sol&cris — 2026
