#
# SPDX-FileCopyrightText: Afnaan Shifau
# SPDX-License-Identifier: Apache-2.0
#

# CodeLinaro's build expects a config for Qualcomm's private compiler.
# These turn it off so everything is built with Android's own clang.
export SDCLANG_CONFIG=vendor/halftone/build/sdclang/sdclang.json
export SDCLANG_AE_CONFIG=vendor/halftone/build/sdclang/ae.json
