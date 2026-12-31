#
# SPDX-FileCopyrightText: Afnaan Shifau
# SPDX-License-Identifier: Apache-2.0
#

# Google apps and the Pixel look, the base every Halftone OS build starts from.
# The vendor/pixel makefiles check this.
WITH_GMS := true

$(call inherit-product, vendor/pixel/gms/products/gms.mk)
$(call inherit-product, vendor/pixel/launcher/products/launcher.mk)
$(call inherit-product, vendor/pixel/themepicker/products/themepicker.mk)
$(call inherit-product, vendor/pixel/clocks/products/clocks.mk)
$(call inherit-product, vendor/pixel/gsans/products/gsans.mk)
$(call inherit-product, vendor/pixel/sounds/common/common-vendor.mk)

# Pixel sounds, unless the device sets its own
PRODUCT_PACKAGES += \
    FrameworkPixelSounds \
    SettingsPixelSounds

PRODUCT_PRODUCT_PROPERTIES += \
    ro.config.ringtone?=Your_new_adventure.ogg \
    ro.config.notification_sound?=Eureka.ogg \
    ro.config.alarm_alert?=Fresh_start.ogg
