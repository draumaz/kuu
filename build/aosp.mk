$(call inherit-product, vendor/ponces/config/common.mk)

# Present only during a private build. Keys are mounted read-only by the host.
ifneq ($(wildcard vendor/kuu-signing/keys.mk),)
include vendor/kuu-signing/keys.mk
endif

PRODUCT_SYSTEM_DEFAULT_PROPERTIES += \
    ro.config.density_override=320

# Stable is a single Duo 1 Android 17 GApps product. Advance this number
# for each new image, even if the platform build timestamp is unchanged.
ifeq ($(TARGET_PRODUCT)-$(TARGET_BUILD_VARIANT),treble_arm64_bgN-user)
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += \
    ro.system.ota.json_url=https://raw.githubusercontent.com/draumaz/kuu/main-17/config/ota.json \
    ro.system.kuu.build=2026122906 \
    ro.system.kuu.channel=stable \
    ro.system.kuu.variant=treble_arm64_bgN
endif

PRODUCT_COPY_FILES += \
    device/phh/treble/display_settings.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/display_settings.xml
