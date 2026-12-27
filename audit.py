"""Compare the bytes of local image sets without printing private identifiers."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZipFile, BadZipFile

FORMATS = {".png", ".bmp", ".jpg", ".jpeg", ".webp", ".gif", ".tif", ".tiff"}


def image(name):
    path = PurePosixPath(str(name).replace(chr(92), "/"))
    return (path.suffix.lower() in FORMATS and "__MACOSX" not in path.parts
            and not path.name.startswith("._"))


def content_id(source):
    digest = sha256()
    for block in iter(lambda: source.read(1024 * 1024), b""):
        digest.update(block)
    return digest.digest()


def inventory(path):
    path = Path(path)
    counts = Counter()
    if path.is_dir():
        for p in path.rglob("*"):
            if image(p) and not p.is_symlink() and p.is_file():
                with p.open("rb") as stream:
                    counts[content_id(stream)] += 1
    else:
        with ZipFile(path) as archive:
            for item in archive.infolist():
                if image(item.filename) and not item.is_dir():
                    with archive.open(item) as stream:
                        counts[content_id(stream)] += 1
    if not counts:
        raise ValueError("No supported image files")
    return counts


def compare(left, right):
    train, validation = inventory(left), inventory(right)
    common = len(train.keys() & validation.keys())
    return dict(
        training_files=sum(train.values()), training_unique=len(train),
        validation_files=sum(validation.values()), validation_unique=len(validation),
        shared_unique=common, validation_only=len(validation) - common,
        union_unique=len(train) + len(validation) - common,
        validation_overlap=round(100 * common / len(validation), 2),
    )


def sample():
    # One-pixel RGB bitmaps generated in memory. The green pixel is renamed.
    import struct

    def pixel(r, g, b):
        header = struct.pack("<2sIHHI", b"BM", 58, 0, 0, 54)
        info = struct.pack("<IiiHHIIiiII", 40, 1, 1, 1, 24, 0, 4, 0, 0, 0, 0)
        return header + info + bytes((b, g, r, 0))

    with TemporaryDirectory() as root:
        left, right = Path(root) / "train", Path(root) / "validation.zip"
        left.mkdir()
        (left / "red.bmp").write_bytes(pixel(255, 0, 0))
        (left / "green.bmp").write_bytes(pixel(0, 255, 0))
        with ZipFile(right, "w") as z:
            z.writestr("val/renamed.bmp", pixel(0, 255, 0))
            z.writestr("val/blue.bmp", pixel(0, 0, 255))
            z.writestr("val/blue_copy.bmp", pixel(0, 0, 255))
        return compare(left, right)


def main():
    import json
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", metavar="PATH")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--fail-on-overlap", action="store_true")
    args = parser.parse_args()
    if len(args.paths) != (0 if args.demo else 2):
        parser.error("Choose --demo or supply the training and validation paths.")
    try:
        stats = sample() if args.demo else compare(*args.paths)
    except (ValueError, OSError, BadZipFile, RuntimeError):
        parser.error("Check both inputs for readable folders or valid ZIPs containing images.")
    print(json.dumps(stats, indent=2))
    return int(args.fail_on_overlap and stats["shared_unique"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
