# The product layer. Lineage's vendor/lineage/config/common.mk inherits vendor/extra/product.mk,
# and the build mounts this dir there. Add PRODUCT_PACKAGES, overlays and properties here.

# The boot test reads this to prove the layer made it into the image
PRODUCT_SYSTEM_PROPERTIES += ro.rom.product=example
