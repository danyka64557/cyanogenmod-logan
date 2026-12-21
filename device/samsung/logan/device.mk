$(call inherit-product, $(SRC_TARGET_DIR)/product/languages_full.mk)

# The gps config appropriate for this device
$(call inherit-product, device/common/gps/gps_us_supl.mk)

# Get non-open-source specific aspects
$(call inherit-product-if-exists, vendor/samsung/logan/logan-vendor.mk)

# Overlays (common BCM)
DEVICE_PACKAGE_OVERLAYS += device/samsung/bcm-common/overlay

# Init files / ramdisk
PRODUCT_COPY_FILES += \
    device/samsung/logan/ramdisk/init.hawaii_ss_logan.rc:root/init.hawaii_ss_logan.rc \
    device/samsung/bcm-common/ramdisk/fstab.hawaii_ss_logan:root/fstab.hawaii_ss_logan \
    device/samsung/bcm-common/ramdisk/ueventd.hawaii_ss_logan.rc:root/ueventd.hawaii_ss_logan.rc \
    device/samsung/bcm-common/ramdisk/init.bcm2166x.usb.rc:root/init.bcm2166x.usb.rc \
    device/samsung/bcm-common/ramdisk/init.bt.rc:root/init.bt.rc \
    device/samsung/bcm-common/ramdisk/init.log.rc:root/init.log.rc \
    device/samsung/bcm-common/ramdisk/lpm.rc:root/lpm.rc \
    device/samsung/bcm-common/ramdisk/vold.fstab:system/etc/vold.fstab \
    device/samsung/bcm-common/bluetooth/bt_vendor.conf:system/etc/bluetooth/bt_vendor.conf

PRODUCT_PROPERTY_OVERRIDES += \
    persist.radio.multisim.config=none \
    ro.telephony.ril_class=SamsungBCMRIL

# Common loganxx (bcm-common)
$(call inherit-product, device/samsung/bcm-common/loganxx.mk)
