"""End-to-end ReSmush.it test: compress a real image and report
before/after sizes. No key needed.

Usage:
    python3 examples/test_resmush.py <input.jpg> [output.jpg]

If no output path is given, it is written next to the input file with
a "-resmush" suffix.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from media_stack.resmush import compress_image_to_file


def main():
    if len(sys.argv) < 2:
        print("usage: python3 examples/test_resmush.py <input.jpg> [output.jpg]")
        return 2
    in_path = sys.argv[1]
    if len(sys.argv) > 2:
        out_path = sys.argv[2]
    else:
        base, ext = os.path.splitext(in_path)
        out_path = f"{base}-resmush{ext or '.jpg'}"

    out_path, src_size, dest_size = compress_image_to_file(in_path, out_path, timeout=180)
    saved = src_size - dest_size
    pct = 100.0 * saved / src_size if src_size else 0.0
    print(f"input:  {in_path} ({src_size:,} bytes)")
    print(f"output: {out_path} ({dest_size:,} bytes)")
    print(f"saved:  {saved:,} bytes ({pct:.1f}% smaller)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
