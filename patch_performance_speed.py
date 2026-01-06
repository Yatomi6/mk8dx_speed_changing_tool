#!/usr/bin/env python3
"""
Patch speed tables in Performance.bin (Mario Kart 8 Deluxe) for terrain sections:
- PRSL (Ground)
- PRSW (Water)
- PRSA (Anti-Gravity)
- PRSG (Glider)

Two modes:
- scale: multiply every float in the target sections by a factor (use --factor or --cc)
- replace: replace all occurrences of a target value by a new value (--target + --value)
"""

import argparse
import re
import struct
from pathlib import Path

SECTION_NAMES = ["PRSL", "PRSW", "PRSA", "PRSG"]


def find_section(data: bytes, name: str) -> tuple[int, int]:
    """Return the start/end offsets of the body of a section."""
    signature = name[::-1].encode() + b"\x15\x00\x01\x00"
    start = data.find(signature)
    if start == -1:
        raise ValueError(f"Section {name} not found")
    body_start = start + 16  # skip name + 0x00010015 + 8 bytes padding
    next_marker = re.search(rb"[A-Z<\?]{4}\x15\x00\x01\x00", data[body_start:])
    body_end = len(data) if not next_marker else body_start + next_marker.start()
    return body_start, body_end


def patch_section(buf: bytearray, name: str, target: float, new_value: float) -> int:
    """Replace target float values inside a named section; return replacements count."""
    start, end = find_section(buf, name)
    count = 0
    for off in range(start, end, 4):
        val = struct.unpack_from("<f", buf, off)[0]
        if abs(val - target) < 1e-6:
            struct.pack_into("<f", buf, off, new_value)
            count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Patch des vitesses terrain dans Performance.bin (PRSL/PRSW/PRSA/PRSG)."
    )
    parser.add_argument("path", type=Path, help="Chemin vers Performance.bin")
    parser.add_argument(
        "--sections",
        nargs="*",
        default=SECTION_NAMES,
        help="Sections à patcher (défaut: PRSL PRSW PRSA PRSG).",
    )
    # scale mode
    parser.add_argument(
        "--factor",
        type=float,
        help="Facteur multiplicatif appliqué à toutes les valeurs des sections ciblées.",
    )
    parser.add_argument(
        "--cc",
        type=int,
        help="Déduit le facteur via ref-factor*(cc/ref-cc). Exemple: --cc 300 avec ref 200 et 1.15.",
    )
    parser.add_argument("--ref-cc", type=int, default=200, help="CC de référence (défaut: 200).")
    parser.add_argument(
        "--ref-factor",
        type=float,
        default=1.15,
        help="Facteur multiplicatif pour ref-cc (défaut: 1.15 pour 200cc vanilla).",
    )
    # replace mode
    parser.add_argument(
        "--target",
        type=float,
        help="Valeur à remplacer (utiliser avec --value). Incompatible avec --factor/--cc.",
    )
    parser.add_argument(
        "--value",
        type=float,
        help="Nouvelle valeur (avec --target).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Fichier de sortie (défaut: écrase le fichier d'entrée).",
    )
    args = parser.parse_args()

    # Validate modes
    scale_mode = args.factor is not None or args.cc is not None
    replace_mode = args.target is not None
    if scale_mode and replace_mode:
        raise SystemExit("Choisir soit --factor/--cc (scale), soit --target/--value (replace), pas les deux.")
    if not scale_mode and not replace_mode:
        raise SystemExit("Spécifie un mode : --factor (ou --cc) ou bien --target/--value.")
    if replace_mode and args.value is None:
        raise SystemExit("Avec --target, il faut aussi --value.")

    if args.cc is not None:
        factor = args.ref_factor * (args.cc / args.ref_cc)
    else:
        factor = args.factor

    buf = bytearray(args.path.read_bytes())
    total = 0
    if scale_mode:
        for name in args.sections:
            try:
                start, end = find_section(buf, name)
            except ValueError as exc:
                print(f"[WARN] {exc}")
                continue
            for off in range(start, end, 4):
                val = struct.unpack_from("<f", buf, off)[0]
                struct.pack_into("<f", buf, off, val * factor)
                total += 1
        print(f"Mode scale: factor={factor}")
    else:
        for name in args.sections:
            try:
                replaced = patch_section(buf, name, args.target, args.value)
            except ValueError as exc:
                print(f"[WARN] {exc}")
                continue
            print(f"{name}: remplacé {replaced} occurrences de {args.target} -> {args.value}")
            total += replaced

    out_path = args.output or args.path
    out_path.write_bytes(buf)
    print(f"Terminé. Écrit {out_path} (modifications: {total})")


if __name__ == "__main__":
    main()
