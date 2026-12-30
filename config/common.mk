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
