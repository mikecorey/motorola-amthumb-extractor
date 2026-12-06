# Motorola AMThumb Extractor

A Python utility for extracting cached image thumbnails from legacy Motorola `amthumb.db` (MABD) databases.

The proprietary binary format was reverse-engineered from a Motorola KRZR microSD card. Thumbnails are stored as bottom-up, little-endian RGB565 bitmaps with 4-byte row alignment.

## Installation

```bash
pip install numpy pillow
```

## Usage

```bash
python3 amthumb_extract.py amthumb.db
```

Extracted thumbnails are saved as PNG files in the `recovered/` directory.

Optionally specify an output directory and enlargement factor:

```bash
python3 amthumb_extract.py amthumb.db -o images -s 6
```

## Compatibility

Tested against a legacy Motorola KRZR thumbnail database. Other Motorola BREW-based phones, including RAZR models, may use the same format but have not been tested.

Cached thumbnails may include images whose original files have been deleted.

## Disclaimer

This is an unofficial tool based on reverse engineering. The complete MABD format specification is not known.
