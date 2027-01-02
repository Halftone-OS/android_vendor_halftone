#
# SPDX-FileCopyrightText: Afnaan Shifau
# SPDX-License-Identifier: Apache-2.0
#

# Google apps and the Pixel look, the base every Halftone OS build starts from.
# The vendor/pixel makefiles check this.
WITH_GMS := true

# No vendor/pixel/launcher, it would replace Halftone Launcher. The apps left out of the others are in
# overlay/HalftoneFrameworksRes/Android.bp.
$(call inherit-product, vendor/pixel/gms/products/gms.mk)
$(call inherit-product, vendor/pixel/themepicker/products/themepicker.mk)
$(call inherit-product, vendor/pixel/clocks/products/clocks.mk)
$(call inherit-product, vendor/pixel/gsans/products/gsans.mk)
$(call inherit-product, vendor/pixel/sounds/common/common-vendor.mk)

# Pixel Weather is in the same place as Pixel Launcher
PRODUCT_SOONG_NAMESPACES += vendor/pixel/launcher/common
PRODUCT_PACKAGES += WeatherPixelPrebuilt_10006113
PRODUCT_COPY_FILES += \
    vendor/pixel/launcher/common/proprietary/product/etc/default-permissions/default-permissions_pixelweather.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/default-permissions/default-permissions_pixelweather.xml

# Pixel sounds, unless the device sets its own
PRODUCT_PACKAGES += \
    FrameworkPixelSounds \
    SettingsPixelSounds

PRODUCT_PRODUCT_PROPERTIES += \
    ro.config.ringtone?=Your_new_adventure.ogg \
    ro.config.notification_sound?=Eureka.ogg \
    ro.config.alarm_alert?=Fresh_start.ogg
