# imgconvert

A tool written in Python, that converts various image formats from one to another.

## Usage

`python imgconvert.py [PATH] --from [FROM_EXT] --to [TO_EXT] --keep`

Here:
  - `[PATH]` - File or folder path\
    If a file is given, it will be converted.\
     If a folder is given, all files inside that folder and its subfolders will be converted. Folder names, starting with underscore, are skipped.
  - `[FROM_EXT]` - Source extension
  - `[TO_EXT]` - Target extension
  - `--keep` - Optional flag. Preserves original files when converting

## Requirements

This script is written in **Python 3.9** and requires **Pillow 11.1.0+**. Optional module `pillow_avif` is supported and adds *.avif* file support.
