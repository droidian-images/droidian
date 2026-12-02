#!/usr/bin/env python3
"""Make the Droidian recovery installer work with Samsung's uppercase partitions."""

from pathlib import Path

path = Path("android-recovery-flashing-template/setup.sh")
text = path.read_text()

helper = '''
# Find a partition by name, trying both lowercase and uppercase.
# Samsung devices expose uppercase partition names (BOOT, RECOVERY, ...).
find_partition() {
    lower="$1"
    upper=$(echo "$lower" | tr '[:lower:]' '[:upper:]')
    for dir in /dev/block/by-name /dev/block/platform/*/by-name; do
        [ -d "$dir" ] || continue
        for name in "$lower" "$upper"; do
            partition=$(find "$dir" -name "$name" 2>/dev/null | head -n 1)
            if [ -n "$partition" ]; then
                echo "$partition"
                return 0
            fi
        done
    done
    return 1
}
'''

marker = "# function to get the partitions where to flash imgs to."
if "find_partition()" not in text:
    if marker not in text:
        raise SystemExit("could not find insertion point in setup.sh")
    text = text.replace(marker, helper + "\n" + marker, 1)

for partition in ("boot", "dtbo", "vbmeta"):
    old = (
        f'partition=$(find /dev/block/by-name -name '
        f'"$target_{partition}_partition" | head -n 1)'
    )
    new = f'partition=$(find_partition "$target_{partition}_partition")'
    if old not in text:
        raise SystemExit(f"could not find {partition} partition lookup in setup.sh")
    text = text.replace(old, new)

path.write_text(text)
print(f"Patched {path}")
