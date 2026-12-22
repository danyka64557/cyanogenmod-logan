# Inherit some common CM stuff.
$(call inherit-product, vendor/cm/config/gsm.mk)
$(call inherit-product, vendor/cm/config/common_full_phone.mk)

# Inherit device configuration
$(call inherit-product, device/samsung/hllte/full_hllte.mk)

## Device identifier. This must come after all inclusions
PRODUCT_RELEASE_NAME := hllte
PRODUCT_DEVICE := hllte
PRODUCT_NAME := cm_hllte
PRODUCT_BRAND := samsung
PRODUCT_MODEL := SM-N7505
PRODUCT_MANUFACTURER := samsung

PRODUCT_BUILD_PROP_OVERRIDES += \
    PRODUCT_NAME=hlltexx \
    PRODUCT_DEVICE=hllte \
    TARGET_DEVICE=hllte \
    PRODUCT_MODEL=SM-N7505 \
    BUILD_FINGERPRINT="samsung/hlltexx/hllte:4.3/JSS15J/N7505XXUANB1:user/release-keys" \
    PRIVATE_BUILD_DESC="hlltexx-user 4.3 JSS15J N7505XXUANB1 release-keys"
