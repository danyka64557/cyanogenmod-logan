LOCAL_PATH := $(call my-dir)

SAMSUNG_TARGETS := logan logands

ifneq ($(filter $(SAMSUNG_TARGETS),$(TARGET_DEVICE)),)
include $(call all-subdir-makefiles,$(LOCAL_PATH))
endif
