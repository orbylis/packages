#!/bin/sh
# Turns the rules OpenRGB generates, which hand every lighting device (and raw SMBus) to whoever is logged in, into
# rules that hand them to the orbylis-rgb group the server runs in.
# Usage: orbylis-udev-rules.sh <generated> <output>
set -eu
grep -q 'TAG+="uaccess"' "$1"
{
    echo '# Generated from openrgb --generate-udev-rules by orbylis-udev-rules.sh. Lighting devices and SMBus belong to'
    echo '# the orbylis-rgb group, not to the logged-in user.'
    sed -E \
        -e '/^KERNEL=="port"/d' \
        -e 's/^KERNEL=="i2c-\[0-99\]\*", TAG\+="uaccess"$/KERNEL=="i2c-[0-9]*", GROUP="orbylis-rgb", MODE="0660"/' \
        -e '/^SUBSYSTEMS==/s/^/SUBSYSTEM=="hidraw|usb|tty", /' \
        -e 's/TAG\+="uaccess"(, TAG\+="[^"]*")?/GROUP="orbylis-rgb", MODE="0660"/' \
        "$1"
    echo '# Acer ENE keyboard controller: I2C HID has no USB vendor and product attributes for the rules above to match'
    echo 'SUBSYSTEM=="hidraw", KERNELS=="0018:0CF2:5130.*", GROUP="orbylis-rgb", MODE="0660"'
} > "$2"
! grep -v '^#' "$2" | grep -q uaccess
