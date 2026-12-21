# Inherit from the proprietary version
-include vendor/samsung/logan/BoardConfigVendor.mk

LOCAL_PATH := device/samsung/bcm-common

# Platform
TARGET_ARCH                   := arm
TARGET_NO_BOOTLOADER          := true
TARGET_BOARD_PLATFORM         := hawaii
TARGET_CPU_ABI                := armeabi-v7a
TARGET_CPU_ABI2               := armeabi
TARGET_ARCH_VARIANT           := armv7-a-neon
TARGET_CPU_SMP                := true
ARCH_ARM_HAVE_TLS_REGISTER    := true
TARGET_BOOTLOADER_BOARD_NAME  := hawaii

# Kernel
BOARD_KERNEL_BASE             := 0x82000000
BOARD_KERNEL_PAGESIZE         := 4096
TARGET_KERNEL_SOURCE          := kernel/samsung/logan

# Partitions (GT-S7270)
BOARD_BOOTIMAGE_PARTITION_SIZE        := 8388608
BOARD_RECOVERYIMAGE_PARTITION_SIZE    := 8388608
BOARD_SYSTEMIMAGE_PARTITION_SIZE      := 1395654656
BOARD_USERDATAIMAGE_PARTITION_SIZE    := 2189426688
BOARD_CACHEIMAGE_PARTITION_SIZE       := 209715200
BOARD_CACHEIMAGE_FILE_SYSTEM_TYPE     := ext4
BOARD_FLASH_BLOCK_SIZE                := 262144
TARGET_USERIMAGES_USE_EXT4            := true

# Bluetooth
BOARD_HAVE_BLUETOOTH                        := true
BOARD_HAVE_BLUETOOTH_BCM                    := true
BOARD_BLUETOOTH_BDROID_BUILDCFG_INCLUDE_DIR := $(LOCAL_PATH)/bluetooth
BOARD_BLUEDROID_VENDOR_CONF                := $(LOCAL_PATH)/bluetooth/libbt_vndcfg_ace3.txt

# Wi-Fi (BCM4330 / bcmdhd)
BOARD_HAVE_SAMSUNG_WIFI     := true
BOARD_WPA_SUPPLICANT_DRIVER := NL80211
WPA_SUPPLICANT_VERSION      := VER_0_8_X
BOARD_WPA_SUPPLICANT_PRIVATE_LIB := lib_driver_cmd_bcmdhd
BOARD_HOSTAPD_DRIVER        := NL80211
BOARD_HOSTAPD_PRIVATE_LIB   := lib_driver_cmd_bcmdhd
BOARD_WLAN_DEVICE           := bcmdhd
BOARD_WLAN_DEVICE_REV       := bcm4330_b1
WIFI_DRIVER_FW_PATH_PARAM   := "/sys/module/dhd/parameters/firmware_path"
WIFI_DRIVER_FW_PATH_STA     := "/system/etc/wifi/bcmdhd_sta.bin"
WIFI_DRIVER_FW_PATH_AP      := "/system/etc/wifi/bcmdhd_apsta.bin"
WIFI_DRIVER_MODULE_PATH     := "/system/lib/modules/dhd.ko"
WIFI_DRIVER_MODULE_NAME     := "dhd"
WIFI_DRIVER_MODULE_ARG      := "firmware_path=/system/etc/wifi/bcmdhd_sta.bin nvram_path=/system/etc/wifi/nvram_net.txt"
WIFI_DRIVER_MODULE_AP_ARG   := "firmware_path=/system/etc/wifi/bcmdhd_apsta.bin nvram_path=/system/etc/wifi/nvram_net.txt"
WIFI_BAND                   := 802_11_ABG

# Resolution (480x800 hdpi)
TARGET_SCREEN_HEIGHT := 800
TARGET_SCREEN_WIDTH  := 480

# Hardware rendering (VideoCore IV)
BOARD_EGL_CFG       := $(LOCAL_PATH)/configs/egl.cfg
USE_OPENGL_RENDERER := true
HWUI_COMPILE_FOR_PERF := true

# Audio
BOARD_USES_ALSA_AUDIO := true

# Enable dex-preoptimization to speed up the first boot sequence
ifeq ($(HOST_OS),linux)
  ifeq ($(WITH_DEXPREOPT),)
    WITH_DEXPREOPT := true
  endif
endif

# Charger
BOARD_CHARGING_MODE_BOOTING_LPM := /sys/class/power_supply/battery/batt_lp_charging

# RIL
BOARD_RIL_CLASS := ../../../device/samsung/bcm-common/ril/

# Recovery
TARGET_RECOVERY_FSTAB           := $(LOCAL_PATH)/ramdisk/recovery.fstab
# fs_mgr fstab used by init (mount_all) in the boot ramdisk
BOARD_RECOVERY_FSTAB_INIT       := $(LOCAL_PATH)/ramdisk/fstab.hawaii_ss_logan
TARGET_USE_CUSTOM_LUN_FILE_PATH := "/sys/class/android_usb/android0/f_mass_storage/lun%d/file"
BOARD_HAS_NO_SELECT_BUTTON      := true
TARGET_RECOVERY_PIXEL_FORMAT    := BGRA_8888
BOARD_SUPPRESS_EMMC_WIPE        := true
