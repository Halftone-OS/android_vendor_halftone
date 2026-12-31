#
# SPDX-FileCopyrightText: Afnaan Shifau
# SPDX-License-Identifier: Apache-2.0
#

# Included by every Halftone OS product, after the device's own makefile.

include vendor/halftone/config/version.mk

# Google apps and Pixel look
$(call inherit-product, vendor/halftone/config/pixel.mk)

# Overlays
PRODUCT_PACKAGES += \
    HalftoneFrameworksRes

# Boot animation, drawn for each screen width by bootanimation/generate.py
HALFTONE_BOOTANIMATION := vendor/halftone/bootanimation/bootanimation-$(TARGET_SCREEN_WIDTH).zip
ifeq ($(wildcard $(HALFTONE_BOOTANIMATION)),)
HALFTONE_BOOTANIMATION := vendor/halftone/bootanimation/bootanimation-1080.zip
endif
PRODUCT_COPY_FILES += \
    $(HALFTONE_BOOTANIMATION):$(TARGET_COPY_OUT_PRODUCT)/media/bootanimation.zip
