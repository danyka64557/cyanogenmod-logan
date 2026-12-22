# CyanogenMod для Samsung: logan (Ace 3) и hllte (Note 3 Neo)

Репозиторий содержит device/vendor-часть двух неофициальных портов:

- **Samsung Galaxy Ace 3 GT-S7270 (logan)** — CyanogenMod 10.1 (Android 4.2.2), стоковое ядро 3.4.5,
  бутлого и обои — оригинальные CM 10.1.
- **Samsung Galaxy Note 3 Neo SM-N7505 (hllte)** — CyanogenMod 10.2 (Android 4.3.1), Exynos 5260,
  стоковое ядро 4.3 (`zImage` закоммичен в `device/samsung/hllte/kernel`).

---

# CyanogenMod 10.1 — Samsung Galaxy Ace 3 GT-S7270 (logan)

- Сборка: `cm_logan-eng`
- Устройство: **только GT-S7270 (logan)**. Не подходит для GT-S7272/7275/других ревизий.
- Актуальная версия: **v9** — https://github.com/danyka64557/cyanogenmod-logan/releases/tag/v9-original-cm

## Скачать (logan v9)

Готовый образ лежит в разделе [Releases](../../releases/latest):
`cm-10.1-20261222-UNOFFICIAL-logan.zip` (179 487 113 Б)

```
md5    662b8ccba4556b426ea5e4d7a1e56559
sha256 2fcc20fe299524f55f2ba3ea30b718a7e107540008b50f1a0d795540b149c607
```

## Что в сборке v9

- Загрузка, экран, GPU VideoCore IV (GLES 1.1/2.0, EGL 1.4, аппаратные gralloc/HWC).
- **Звук**: ALSA-конфиг и фильтры BCM из стоковой вендорки.
- **Камера и медиа**: `mediaserver` стабилен, OMX-компоненты (21 шт.) загружаются;
  добавлены блобы `libseccameracore.so`, `libseccameraeffect.so`, `libseccamera_jni.so`,
  `libsecmediarecorder_jni.so`, `libSR_AudioIn.so`.
- **Wi-Fi**: драйвер `dhd.ko`, `wlan0`/`p2p0`, `wpa_supplicant`, сканирование сетей работает.
- **Bluetooth**: `bt_vendor.conf` (`UartPort = /dev/ttyS0`, прошивка
  `BCM4330B1_002.001.003.0967.1173.hcd` в `/system/bin/`) и `libbt_vndcfg_ace3.txt`
  (`BOARD_BLUEDROID_VENDOR_CONF`); проверено на устройстве: включается, имя «Galaxy Ace 3»,
  MAC `5C:3C:27:76:8F:DD`.
- **Датчики**: `sensord` работает, 4 hw-датчика + fusion, акселерометр отдаёт реальные значения.
- **Связь/RIL**: в `SamsungBCMRIL` добавлены Samsung-совместимый `dial()` (доп. `writeInt(0)`
  после `clirMode`) и OEM-команда `BRCM 0x00 0x30` при подключении RIL (SIM0 для данных).
  В сборку также входят стоковые `apns-conf.xml` и `spn-conf.xml`.
- **StrictMode**: отключены красные полосы при разблокировке (`persist.sys.strictmode.disable=true`).
- **Оригинальное оформление CM 10.1**: штатные бутлого и обои CyanogenMod, все штатные приложения CM.
- Оптимизация Dalvik (`heapstartsize=8m`, `heapgrowthlimit=96m`, `heapsize=256m`,
  `heapminfree=2m`, `heapmaxfree=8m`, `dexopt-flags=m=y`, `ro.HOME_APP_ADJ=1`).

## Не проверялось / ограничения

- **SIM/RIL**: на тесте до добавления RIL-фикса SIM определялась как `ABSENT`
  (`GET_SIM_STATUS CARDSTATE_ABSENT`); звонки, SMS и мобильный интернет после фикса не проверены —
  нужен тест с заведомо рабочей SIM и свежий `logcat -b radio` (см. `docs/findings.md`, п. 36).
- GPS-фикс координат на улице, запись видео/фронтальная камера, Bluetooth-спаривание/гарнитура,
  Wi-Fi Direct-соединение.
- Сборка `eng`: включены `adb root` и `ro.debuggable=1`; SELinux в ядре отключён.
- Прошивка неофициальная (UNOFFICIAL), используй на свой риск.

## Установка (через TWRP)

Перед началом сделай **Nandroid-бэкап** (обязательно разделы **efs** и **modem** — там IMEI).

1. Загрузи телефон в TWRP (3.0.2 проверено).
2. Wipe → Advanced Wipe: `Dalvik/ART Cache`, `Cache`, `System`, `Data`.
   **Не трогай `EFS` и `Modem`.**
3. Install → выбери `cm-10.1-20261222-UNOFFICIAL-logan.zip`.
4. Reboot → System. Первая загрузка ~40–180 с.

Образ обновляет только `/boot` и `/system`; `/efs`, `/modem` и recovery не затрагиваются.

## Исходники

- `device/samsung/logan/` — `BoardConfig.mk`, `cm.mk`, `full_logan.mk`, `device.mk`, `ramdisk/init.hawaii_ss_logan.rc`
- `device/samsung/bcm-common/` — `BoardConfigCommon.mk`, `loganxx.mk`, `bluetooth/`, `overlay/`,
  `ril/`, `ramdisk/`, общие конфиги
- `vendor/samsung/logan/` — `logan-vendor.mk`, `BoardConfigVendor.mk`
  (проприетарные блобы из стока в репозиторий не выкладываются — их нужно извлечь из своей стоковой прошивки)
- `patches/` — правка `vendor/cm` (комментарий недоступного Term.apk)
- `docs/findings.md` — подробный журнал: что не работало и как починено

Сборка (Ubuntu 14.04 в Docker, обязательно `LANG=C.UTF-8`):

```bash
. build/envsetup.sh
lunch cm_logan-eng
mka -j8 bacon
```

Перед сборкой применить патч из `patches/`:

```bash
git -C vendor/cm apply ../../patches/vendor-cm-config.patch
```

При изменении `PRODUCT_PROPERTY_OVERRIDES` удаляй `out/target/product/logan/system/build.prop`
перед сборкой — иначе `build.prop` не перегенерируется.

---

# CyanogenMod 10.2 (Android 4.3.1) — Samsung Galaxy Note 3 Neo SM-N7505 (hllte)

Неофициальный порт CyanogenMod 10.2 для **Samsung Galaxy Note 3 Neo SM-N7505**
(hllte, Exynos 5260, стоковое ядро Samsung 4.3, стоковая прошивка N7505XXUANB1).
Сборка: `cm_hllte-eng`.

- Устройство: **только SM-N7505 (hllte)**.
- Версия: **hllte-v1** — https://github.com/danyka64557/cyanogenmod-logan/releases/tag/hllte-v1
- Файл: `cm-10.2-20261222-UNOFFICIAL-hllte.zip` (216 490 155 Б)

```
md5    8b8f5ea6042b3b8122ab59cbf712a9aa
sha256 4afbd269994e2b2be72108fc11d06a1148b4f755e9fcd7ad574292dc28e91591
```

## Что в сборке hllte

- **Ядро и ramdisk**: стоковый `zImage` (4.3, base `0x10000000`, pagesize 2048),
  cmdline `androidboot.hardware=universal5260 androidboot.selinux=permissive`;
  стоковые `init.universal5260.rc`, `init.universal5260.usb.rc`, `init.wifi.rc`,
  `ueventd.universal5260.rc`, `fstab.universal5260`, `lpm.rc` и бинарник `cbd`
  (cpboot-daemon) в ramdisk.
- **HAL из стока 4.3**: камера (`camera.universal5260.so` + `libexynoscamera`,
  `libhwjpeg`, `libexynosv4l2`), аудио (`audio.primary.universal5260.so`,
  `audio_policy.universal5260.so`, ymc/ysound, Samsung-эффекты), сенсоры
  (`sensors.universal5260.so` + invensense), GPS (`gpsd`, `gps.default.so`),
  `gralloc/hwcomposer/lights/power.exynos5.so`, `keystore.universal5260.so`,
  GPU `vendor/lib/egl/libGLES_mali.so` (GLES 3.0) + `egl.cfg` (`0 0 mali`).
- **RIL**: CM-шные `rild`/`libril` из исходников + стоковый `libsec-ril.so`;
  `ro.telephony.ril_class=SamsungExynos4RIL`, `rild.libpath=/system/lib/libsec-ril.so`,
  `rild.libargs=-d /dev/ttyS0` (в `system.prop`).
- **Bluetooth**: `bt_vendor.conf` (`UartPort = /dev/ttySAC3`, прошивка
  `BT_FW_VER_BCM4339_003.001.009.0043.0213_H_Lite-LTE.hcd` в `/vendor/firmware/`),
  `libbt_vndcfg.txt` (`BOARD_BLUEDROID_VENDOR_CONF`), `bdroid_buildcfg.h`.
- **Wi-Fi**: `bcmdhd` (встроенный в ядро), `WIFI_DRIVER_FW_PATH_PARAM=/sys/module/dhd/parameters/firmware_path`,
  прошивки `bcmdhd_{sta,apsta,ibss,mfg}.bin` + `nvram_net.txt`, `lib_driver_cmd_bcmdhd`
  (`BOARD_WPA_SUPPLICANT_PRIVATE_LIB` / `BOARD_HOSTAPD_PRIVATE_LIB`).
- **Медиа**: OMX Exynos (`libOMX.Exynos.*`, `libExynosOMX*`, `libsomx*`),
  `libstagefrighthw`, `media_codecs.xml`/`media_profiles.xml` из стока.
- **Разделы** (из стокового fstab): system `mmcblk0p18`, data `p21`, cache `p19`,
  efs `p3`, boot `p9`, recovery `p10`; `recovery.fstab` (v2) тоже в дереве.

## Не проверялось / ограничения

- **На устройстве не тестировалось**: устройства SM-N7505 нет, TWRP/кастомного
  recovery нет — прошивка и тесты не выполнялись. Всё (загрузка, экран, RIL/SIM,
  Wi-Fi, Bluetooth, камера, звук, GPS) требует проверки после установки.
- SIM/звонки/SMS/интернет, GPS-фикс, Wi-Fi Direct, NFC — не проверены.
- SELinux: в cmdline стоит `androidboot.selinux=permissive` (CM-сеполиси не
  настроены под стоковые бинарники).
- Сборка `eng`: `adb root` и `ro.debuggable=1` включены.
- Прошивка неофициальная (UNOFFICIAL), используй на свой риск.

## Установка (hllte)

TWRP/кастомного recovery нет — ставь через **Heimdall на Linux** (подробная инструкция:
`docs/flash-heimdall.md`), пакет образов: `hllte-flash/` (`boot.img` + `system.raw.img`).

Кратко:

```bash
sudo dnf install heimdall
heimdall detect && heimdall print-pit > hllte.pit   # проверить разделы BOOT/SYSTEM
heimdall flash --BOOT boot.img --SYSTEM system.raw.img
```

Прошиваются **только BOOT и SYSTEM**; `/efs`, `/modem`, `/data` не трогаются.
Перед прошивкой сделай бэкап данных и (желательно) сброс к заводским настройкам в
стоковой системе. Nandroid-бэкап без recovery невозможен — после прошивки
откат только образами стока.

Если появится TWRP, штатный путь:

1. Загрузи телефон в TWRP.
2. Wipe → Advanced Wipe: `Dalvik/ART Cache`, `Cache`, `System`, `Data`.
   **Не трогай `EFS` и `Modem`.**
3. Install → выбери `cm-10.2-20261222-UNOFFICIAL-hllte.zip`.
4. Reboot → System. Первая загрузка ~40–180 с.

Образ обновляет только `/boot` и `/system`; `/efs`, `/modem` и recovery не затрагиваются.

## Исходники (hllte)

- `device/samsung/hllte/` — `BoardConfig.mk`, `cm.mk`, `full_hllte.mk`, `device_hllte.mk`,
  `system.prop`, `rootdir/` (стоковые init rc/fstab/ueventd), `bluetooth/`,
  `configs/egl.cfg`, `recovery.fstab`, `prebuilt/cbd`, `kernel` (стоковый `zImage`)
- `vendor/samsung/hllte/` — `hllte-vendor.mk` (583 файла из стокового дампа
  N7505XXUANB1), `BoardConfigVendor.mk`, `AndroidBoardVendor.mk`
  (проприетарные блобы в репозиторий не выкладываются — их нужно извлечь из своей
  стоковой прошивки, список путей в `hllte-vendor.mk`)
- `patches/vendor-cm-config-cm102-term.patch` — комментарий недоступного Term.apk
  в `vendor/cm/config/common.mk` (дерево CM 10.2)

Сборка (Ubuntu 14.04 в Docker, обязательно `LANG=C.UTF-8`):

```bash
git -C vendor/cm apply ../../patches/vendor-cm-config-cm102-term.patch
. build/envsetup.sh
lunch cm_hllte-eng
mka -j8 bacon
```

---

## Благодарности

- CyanogenMod Team — CM 10.1
- Samsung / Broadcom — стоковая прошивка S7270XXUANK1 и ядро 3.4.5

*Проект не связан с Samsung, CyanogenMod и Broadcom. Все торговые марки принадлежат их владельцам.*
