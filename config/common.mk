#
# SPDX-FileCopyrightText: Afnaan Shifau
# SPDX-License-Identifier: Apache-2.0
#

# Included by every Halftone OS product, after the device's own makefile.

include vendor/halftone/config/version.mk

# Fonts to choose from. Has to come before vendor/pixel, whose fonts_customization.xml it replaces.
PRODUCT_COPY_FILES += \
    vendor/halftone/fonts/fonts_customization.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/fonts_customization.xml \
    $(foreach font,$(notdir $(wildcard vendor/halftone/fonts/files/*.ttf)),\
        vendor/halftone/fonts/files/$(font):$(TARGET_COPY_OUT_PRODUCT)/fonts/$(font))
PRODUCT_PACKAGES += \
    HalftoneDisplayFonts \
    HalftoneFontGeist \
    HalftoneFontGoogleSansFlex \
    HalftoneFontInterTight \
    HalftoneFontOnePlusSans \
    HalftoneFontOriginal

# System UI, Settings and Phone of the Qualcomm source do not start without these
PRODUCT_PACKAGES += \
    extphonelib \
    extphonelib.xml \
    ims-ext-common \
    ims_ext_common.xml \
    qti-telephony-utils \
    qti_telephony_utils.xml

# Google apps and Pixel look
ifneq ($(HALFTONE_WITH_PIXEL),false)
$(call inherit-product, vendor/halftone/config/pixel.mk)
endif

# Overlays
PRODUCT_PACKAGES += \
    HalftoneFrameworksRes \
    HalftoneSettingsRes \
    HalftoneSystemUIRes

# Boot animation, drawn for each screen width by bootanimation/generate.py
HALFTONE_BOOTANIMATION := vendor/halftone/bootanimation/bootanimation-$(TARGET_SCREEN_WIDTH).zip
ifeq ($(wildcard $(HALFTONE_BOOTANIMATION)),)
HALFTONE_BOOTANIMATION := vendor/halftone/bootanimation/bootanimation-1080.zip
endif
PRODUCT_COPY_FILES += \
    $(HALFTONE_BOOTANIMATION):$(TARGET_COPY_OUT_PRODUCT)/media/bootanimation.zip
