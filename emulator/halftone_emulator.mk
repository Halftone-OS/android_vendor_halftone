#
# SPDX-FileCopyrightText: Halftone OS
# SPDX-License-Identifier: Apache-2.0
#

# Halftone OS for the Android emulator, to try the interface on a PC before it goes on a phone.

# The Google apps are only made for arm64
HALFTONE_WITH_PIXEL := false

$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit_only.mk)
$(call inherit-product, device/generic/goldfish/board/emu64x/details.mk)

# Before the emulator's own files, as the first of two files for the same place is used
$(call inherit-product, vendor/halftone/config/common.mk)
$(call inherit-product, device/generic/goldfish/product/phone.mk)

PRODUCT_ENFORCE_ARTIFACT_PATH_REQUIREMENTS := relaxed
PRODUCT_SDK_ADDON_SYS_IMG_SOURCE_PROP := \
    device/generic/goldfish/64bitonly/product/phone_source.prop_template

PRODUCT_PACKAGES += HalftoneGlyph
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += packages/apps/HalftoneGlyph/sepolicy

PRODUCT_NAME := halftone_emulator
PRODUCT_DEVICE := emu64x
PRODUCT_BRAND := Halftone
PRODUCT_MANUFACTURER := Halftone
PRODUCT_MODEL := Halftone OS on an emulator
