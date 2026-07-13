"""
Recursively convert all images in a given directory
and its subdirectories from one extension to another.

Skip directory by adding _ to it's name.
"""

import os
import sys
import argparse
from PIL import Image
try:
    import pillow_avif  # AVIF support
    avif_available = True
except ImportError:
    avif_available = False


def convert_file(path, file_name, from_ext, to_ext, keep_original):
    """Convert a single image file from from_ext to to_ext."""
    t = len(from_ext) + 1
    if file_name.lower().endswith(f".{from_ext}"):
        base_name = file_name[:-t]
        try:
            img = Image.open(os.path.join(path, file_name))
            output_path = os.path.join(path, f"{base_name}.{to_ext}")

            is_animated = False
            try:
                img.seek(1)
                is_animated = True
                img.seek(0)
            except EOFError:
                is_animated = False
            
            if is_animated:
                frames = []
                durations = []
                try:
                    i = 0
                    while True:
                        img.seek(i)
                        frames.append(img.convert("RGBA"))
                        durations.append(img.info.get("duration", 100))
                        i += 1
                except EOFError:
                    pass
                
                frames[0].save(
                    output_path,
                    save_all=True,
                    append_images=frames[1:],
                    duration=durations,
                    loop=0
                )
            else:
                img.save(output_path)
            
            if not keep_original:
                os.remove(os.path.join(path, file_name))
            sys.stderr.write(f"Converted: {output_path}\n")
            return 1
        except Exception as e:
            sys.stderr.write(f"Error converting {os.path.join(path, file_name)}: {e}\n")
            return 0
    return 0


def convert_folder(path, from_ext, to_ext, keep_original):
    """Recursively convert images in directory and subdirectories."""
    if os.path.basename(path).startswith("_"):
        return 0

    count = 0
    sys.stdout.write(f"Checking: {path}\n")
    try:
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            if os.path.isfile(item_path):
                count += convert_file(path, item, from_ext, to_ext, keep_original)
            elif os.path.isdir(item_path):
                count += convert_folder(item_path, from_ext, to_ext, keep_original)
    except PermissionError as e:
        sys.stderr.write(f"Permission denied accessing {path}: {e}\n")
    
    return count


def main():
    parser = argparse.ArgumentParser(
        description="Recursively convert images from one format to another."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help='Root directory to scan. Default: current directory "."'
    )
    parser.add_argument(
        "-f", "--from",
        dest="from_ext",
        default="webp",
        help="Source extension (e.g., webp, jpg, avif). Default: webp"
    )
    parser.add_argument(
        "-t", "--to",
        dest="to_ext",
        default="png",
        help="Target extension (e.g., png, jpg). Default: png"
    )
    parser.add_argument(
        "-k", "--keep",
        action="store_true",
        help="Keep original files after conversion. Default: False"
    )

    args = parser.parse_args()

    if not os.path.exists(args.path):
        sys.stderr.write(f"Error: Path '{args.path}' does not exist\n")
        sys.exit(1)

    if os.path.isfile(args.path):
        dirname = os.path.dirname(args.path)
        basename = os.path.basename(args.path)
        ext = basename.split(".")[-1]
        if ext == "avif" and not avif_available:
            sys.stdout.write("Module 'pillow_avif' was not found. Can't convert from .avif")
            sys.exit(1)
        sys.stdout.write(f"Converting from .{ext} to .{args.to_ext}\n")
        converted_count = convert_file(
            path=dirname,
            file_name=basename,
            from_ext=ext,
            to_ext=args.to_ext.lower(),
            keep_original=args.keep
        )
    elif os.path.isdir(args.path):
        sys.stdout.write(f"Converting from .{args.from_ext} to .{args.to_ext}\n")
        converted_count = convert_folder(
            path=args.path,
            from_ext=args.from_ext.lower(),
            to_ext=args.to_ext.lower(),
            keep_original=args.keep
        )
    sys.stdout.write(f"Converted {converted_count} {'file' if converted_count == 1 else 'files'}!\n")
    sys.stdout.write("Done.\n")


if __name__ == "__main__":
    main()
