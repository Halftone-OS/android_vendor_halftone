#
# SPDX-FileCopyrightText: Afnaan Shifau
# SPDX-License-Identifier: Apache-2.0
#

HALFTONE_VERSION := 1.0
HALFTONE_CODENAME := Aquatint

# Set to OFFICIAL by the release scripts only
HALFTONE_BUILD_TYPE ?= UNOFFICIAL

PRODUCT_SYSTEM_EXT_PROPERTIES += \
    ro.halftone.version=$(HALFTONE_VERSION) \
    ro.halftone.codename=$(HALFTONE_CODENAME) \
    ro.halftone.build_type=$(HALFTONE_BUILD_TYPE)
