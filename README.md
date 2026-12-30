# vendor/halftone

What makes a build Halftone OS: version, defaults and overlays shared by all
devices. Nothing in here may name a device. A device joins by adding this line
to its product makefile:

```
$(call inherit-product, vendor/halftone/config/common.mk)
```
