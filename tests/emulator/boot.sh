#!/bin/bash
# Installs /image.zip as an SDK system image, makes an AVD for it and boots it headless.
set -euo pipefail
unzip -q /image.zip -d /tmp/img
abi=$(ls /tmp/img)
props=/tmp/img/$abi/source.properties
# Reason: the SDK path must match what source.properties declares, or avdmanager rejects the image
api=$(sed -n 's/^AndroidVersion.ApiLevel=//p' "$props")
tag=$(sed -n 's/^SystemImage.TagId=//p' "$props")
dir=/sdk/system-images/android-$api/$tag
mkdir -p "$dir" && mv "/tmp/img/$abi" "$dir/"
echo no | avdmanager create avd -n boot -k "system-images;android-$api;$tag;$abi" --force
# Reason: the modem simulator dials ::1, which a container without IPv6 can't resolve; it isn't
# needed to boot, and with it on the image never finished booting in our runs
exec emulator -avd boot -no-window -no-audio -no-snapshot -no-boot-anim -gpu swiftshader_indirect \
  -feature -ModemSimulator "$@"
