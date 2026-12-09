#!/bin/bash
# Kernel recipe, run as root in a plain Ubuntu container with /src (kernel source),
# /out (result) and /recipe (this dir). Builds the emulator kernel from source and lays
# out /out like prebuilts/qemu-kernel/x86_64/$KERNEL_USE, which the ROM build mounts over.
set -euxo pipefail
apt-get update -qq && apt-get install -y -qq git curl python3 repo rsync cpio >/dev/null
git config --global user.email build@localhost && git config --global user.name build
cd /src
[ -d .repo ] || repo init -q -u https://android.googlesource.com/kernel/manifest -b "$MANIFEST_BRANCH" --depth=1
# Reason: googlesource throttles (429) bigger syncs
repo sync -q -c -j2 --no-tags --force-sync --retry-fetches=10
tools/bazel run --config=fast //common:kernel_x86_64_dist -- --destdir=/tmp/gki
tools/bazel run --config=fast //common-modules/virtual-device:virtual_device_x86_64_dist -- --destdir=/tmp/virt
# Reason: same split as prebuilts/qemu-kernel/update_emu_kernels.sh: the GKI build's modules,
# then the virtual device's own
mkdir -p /out/gki_modules /out/goldfish_modules
cp /tmp/gki/*.ko /out/gki_modules/
for ko in /tmp/virt/*.ko; do
  [ -e "/out/gki_modules/$(basename "$ko")" ] || cp "$ko" /out/goldfish_modules/
done
cp /tmp/gki/bzImage "/out/kernel-$KERNEL_USE"
chown -R "$HOST_UID" /out
