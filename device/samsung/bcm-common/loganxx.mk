# Common Samsung Broadcom hawaii (logan) product configuration for CM 10.1

# Use high-density artwork where available
PRODUCT_LOCALES          += hdpi
PRODUCT_AAPT_CONFIG      := normal hdpi
PRODUCT_AAPT_PREF_CONFIG := hdpi

# These are the hardware-specific features
PRODUCT_COPY_FILES += \
    frameworks/native/data/etc/handheld_core_hardware.xml:system/etc/permissions/handheld_core_hardware.xml \
    frameworks/native/data/etc/android.hardware.camera.front.xml:system/etc/permissions/android.hardware.camera.front.xml \
    frameworks/native/data/etc/android.hardware.camera.flash-autofocus.xml:system/etc/permissions/android.hardware.camera.flash-autofocus.xml \
    frameworks/native/data/etc/android.hardware.telephony.gsm.xml:system/etc/permissions/android.hardware.telephony.gsm.xml \
    frameworks/native/data/etc/android.hardware.location.xml:system/etc/permissions/android.hardware.location.xml \
    frameworks/native/data/etc/android.hardware.location.gps.xml:system/etc/permissions/android.hardware.location.gps.xml \
    frameworks/native/data/etc/android.hardware.wifi.xml:system/etc/permissions/android.hardware.wifi.xml \
    frameworks/native/data/etc/android.hardware.wifi.direct.xml:system/etc/permissions/android.hardware.wifi.direct.xml \
    frameworks/native/data/etc/android.hardware.sensor.accelerometer.xml:system/etc/permissions/android.hardware.sensor.accelerometer.xml \
    frameworks/native/data/etc/android.hardware.sensor.compass.xml:system/etc/permissions/android.hardware.sensor.compass.xml \
    frameworks/native/data/etc/android.hardware.sensor.gyroscope.xml:system/etc/permissions/android.hardware.sensor.gyroscope.xml \
    frameworks/native/data/etc/android.hardware.sensor.light.xml:system/etc/permissions/android.hardware.sensor.light.xml \
    frameworks/native/data/etc/android.hardware.sensor.proximity.xml:system/etc/permissions/android.hardware.sensor.proximity.xml \
    frameworks/native/data/etc/android.hardware.touchscreen.multitouch.jazzhand.xml:system/etc/permissions/android.hardware.touchscreen.multitouch.jazzhand.xml \
    frameworks/native/data/etc/android.software.sip.voip.xml:system/etc/permissions/android.software.sip.voip.xml \
    frameworks/native/data/etc/android.hardware.usb.accessory.xml:system/etc/permissions/android.hardware.usb.accessory.xml \
    frameworks/native/data/etc/android.hardware.usb.host.xml:system/etc/permissions/android.hardware.usb.host.xml \
    packages/wallpapers/LivePicker/android.software.live_wallpaper.xml:system/etc/permissions/android.software.live_wallpaper.xml

# EGL configuration
PRODUCT_COPY_FILES += \
    device/samsung/bcm-common/configs/egl.cfg:system/lib/egl/egl.cfg

# Prebuilt keylayouts
PRODUCT_COPY_FILES += \
    device/samsung/bcm-common/keylayouts/bcm_headset.kl:system/usr/keylayout/bcm_headset.kl \
    device/samsung/bcm-common/keylayouts/bcm_keypad_v2.kl:system/usr/keylayout/bcm_keypad_v2.kl \
    device/samsung/bcm-common/keylayouts/gpio-keys.kl:system/usr/keylayout/gpio-keys.kl \
    device/samsung/bcm-common/keylayouts/samsung-keypad.kl:system/usr/keylayout/samsung-keypad.kl

# Filesystem management tools
PRODUCT_PACKAGES += \
    setup_fs \
    e2fsck

# Misc modules
PRODUCT_PACKAGES += \
    audio.a2dp.default \
    libaudio-resampler \
    Torch \
    charger \
    charger_res_images

# KSM
PRODUCT_PROPERTY_OVERRIDES += \
    ro.ksm.default=0

# Insecure ADBD (eng/userdebug) and default USB config
ADDITIONAL_DEFAULT_PROPERTIES += \
    ro.adb.secure=0 \
    persist.service.adb.enable=1

PRODUCT_DEFAULT_PROPERTY_OVERRIDES += \
    persist.sys.usb.config=mtp

# Device properties (from stock system.prop)
PRODUCT_PROPERTY_OVERRIDES += \
    rild.libpath=/system/lib/libbrcm_ril.so \
    ro.sf.lcd_density=240 \
    ro.lcd_brightness=160 \
    ro.lcd_min_brightness=20 \
    ro.product.multi_touch_enabled=true \
    ro.product.max_num_touch=2 \
    ro.opengles.version=131072 \
    debug.hwui.render_dirty_regions=false \
    persist.sys.strictmode.disable=true \
    brcm.graphics.async_errors=false \
    brcm.hwc.no-hdmi-trans=1 \
    ro.ril.hsxpa=1 \
    ro.ril.gprsclass=10 \
    persist.sys.dataprefer.simid=0 \
    wifi.interface=wlan0 \
    mobiledata.interfaces=rmnet0 \
    ro.telephony.call_ring.multiple=0 \
    ro.telephony.call_ring=0 \
    ro.com.google.locationfeatures=1 \
    ro.com.google.networklocation=1 \
    ro.kernel.android.checkjni=0 \
    dalvik.vm.checkjni=false \
    net.streaming.rtsp.uaprof=http://wap.samsungmobile.com/uaprof/

# Dalvik heap tuning for 1GB RAM / hdpi (smoother apps, fewer GC pauses)
PRODUCT_PROPERTY_OVERRIDES += \
    dalvik.vm.heapstartsize=8m \
    dalvik.vm.heapgrowthlimit=96m \
    dalvik.vm.heapsize=256m \
    dalvik.vm.heaptargetutilization=0.75 \
    dalvik.vm.heapminfree=2m \
    dalvik.vm.heapmaxfree=8m \
    dalvik.vm.dexopt-flags=m=y \
    ro.HOME_APP_ADJ=1

# NOTE: package selection is done in vendor/cm/config (common.mk, common_full.mk)
# and build/target/product (core.mk, generic_no_telephony.mk) because
# PRODUCT_PACKAGES entries from inherited product makefiles are resolved later.

PRODUCT_BUILD_PROP_OVERRIDES += BUILD_UTC_DATE=0
