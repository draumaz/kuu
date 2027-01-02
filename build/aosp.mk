$(call inherit-product, vendor/ponces/config/common.mk)

# Present only during a private build. Keys are mounted read-only by the host.
ifneq ($(wildcard vendor/kuu-signing/keys.mk),)
include vendor/kuu-signing/keys.mk
endif

PRODUCT_SYSTEM_DEFAULT_PROPERTIES += \
    ro.config.density_override=320

# Use the picker's Päiväkuu artwork before framework size-specific fallbacks.
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += ro.config.wallpaper=/system/etc/duo/paivakuu.jpg
PRODUCT_COPY_FILES += \
    treble_app/app/src/main/res/drawable-nodpi/kuu_paivakuu.jpg:$(TARGET_COPY_OUT_SYSTEM)/etc/duo/paivakuu.jpg

# Android seeds these once after scanning internal media.
PRODUCT_PRODUCT_PROPERTIES += \
    ro.config.ringtone=CANISMAJOR.ogg \
    ro.config.notification_sound=Lalande.ogg \
    ro.config.alarm_alert=Argon.ogg

# Shared by Shell and Kuu Settings. A saved user override still wins.
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += persist.sys.phh.duo.multisplit=1

# Stable is a single Duo 1 Android 17 GApps product. Advance this number
# for each new image, even if the platform build timestamp is unchanged.
ifeq ($(TARGET_PRODUCT)-$(TARGET_BUILD_VARIANT),treble_arm64_bgN-user)
# The controller also checks the original Duo hardware and enforcing state.
ifeq ($(KUU_USB_IMAGE_TEST),true)
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += ro.system.kuu.usb_image_channel=experimental
else
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += ro.system.kuu.usb_image_channel=production
endif
PRODUCT_PACKAGES += KuuHostImage
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += ro.system.kuu.usb_image=true
PRODUCT_COPY_FILES += device/phh/treble/hostimage/kuu-usb.rc:$(TARGET_COPY_OUT_SYSTEM)/etc/init/kuu-usb.rc
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += device/phh/treble/hostimage/policy
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += \
    ro.system.kuu.build=2027010103 \
    ro.system.kuu.variant=treble_arm64_bgN
ifneq ($(wildcard vendor/kuu-signing/keys.mk),)
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += \
    ro.system.ota.json_url=https://raw.githubusercontent.com/draumaz/kuu/main-17/config/ota-signed.json \
    ro.system.kuu.channel=signed-stable
else
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += ro.system.kuu.channel=local
endif
endif

PRODUCT_COPY_FILES += \
    device/phh/treble/display_settings.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/display_settings.xml
