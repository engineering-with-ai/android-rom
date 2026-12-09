# [android-rom] 🤖

![](https://img.shields.io/gitlab/pipeline-status/engineering-with-ai/android-rom?branch=main&logo=gitlab)
![](https://img.shields.io/badge/lineage-24.0-gray?logo=lineageos)

A ROM as a thin layer over a read-only upstream (LineageOS). Upstream source is synced, never edited:
our changes are local manifests, a vendor layer mounted at Lineage's `vendor/extra` seam, builder
hooks, and a kernel built from source and mounted over the emulator's prebuilt one.

| dir | what |
|---|---|
| `manifests/` | repo local manifests (`*.xml`): extra upstream projects |
| `vendor/<product>/` | the product layer: `product.mk` (packages, overlays, properties) |
| `kernel/` | `build.sh`, the kernel recipe; output is laid out like `prebuilts/qemu-kernel/x86_64/<ver>` |
| `hooks/` | [docker-lineage-cicd](https://github.com/lineageos4microg/docker-lineage-cicd) userscripts |
| `src/` | the stages (`kernel`, `rom`, `release`) and their unit tests |
| `tests/` | boot test: the built image in a headless emulator container, driven over adb |
| `cfg.yml` | config; `beta` is the CI build host |

## Build host

Lineage 24 wants ~300 GB disk, 40 GB free RAM plus swap (soong analysis alone passes 41.6 GB), `/dev/kvm`
for the boot test, and a GitLab shell runner in the `docker` and `kvm` groups. `rom.pause` lists
containers to stop while the ROM builds.

## Run

```bash
ENV=beta uv run poe kernel       # emulator kernel from source -> <rom.dir>/kernel/out
ENV=beta uv run poe rom          # Lineage + vendor layer (+ that kernel, if built) -> <rom.dir>/zips
ENV=beta uv run poe integration  # boot it in the emulator
```

The builder exits 0 even when its hooks fail, so each stage checks for its output instead, and
clears the old one first so a stale file never passes.

## CI

`check -> kernel -> rom -> boot-test -> release -> mirror`. Build stages run on `main` only, one
pipeline at a time. Release uploads the image and kernel as GitLab generic packages and cuts a
release named `<branch>-<pipeline iid>`.
