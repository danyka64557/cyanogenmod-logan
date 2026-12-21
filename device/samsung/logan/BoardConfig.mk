# Inherit common Samsung Broadcom (hawaii) configuration
-include device/samsung/bcm-common/BoardConfigCommon.mk

LOCAL_PATH := device/samsung/logan

# Assert device name for OTAs
TARGET_OTA_ASSERT_DEVICE := logan,S7270,GT-S7270,hawaii

# Kernel (stock Samsung 3.4.5 for GT-S7270)
TARGET_KERNEL_SOURCE := kernel/samsung/logan
TARGET_KERNEL_CONFIG := bcm21664_hawaii_ss_logan_rev03_defconfig

# Inherit from the proprietary version
-include vendor/samsung/logan/BoardConfigVendor.mk
