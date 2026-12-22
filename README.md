# CyanogenMod 10.1 (Android 4.2.2) для Samsung Galaxy Ace 3 GT-S7270 (logan)

Неофициальный порт CyanogenMod 10.1 для **Samsung Galaxy Ace 3 GT-S7270**
(logan, SoC Broadcom BCM21664, стоковое ядро Samsung 3.4.5). Бутлого и обои — оригинальные CyanogenMod 10.1.

- Сборка: `cm_logan-eng`
- Устройство: **только GT-S7270 (logan)**. Не подходит для GT-S7272/7275/других ревизий.
- Актуальная версия: **v9** — https://github.com/danyka64557/cyanogenmod-logan/releases/tag/v9-original-cm

## Скачать (v9)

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

## Благодарности

- CyanogenMod Team — CM 10.1
- Samsung / Broadcom — стоковая прошивка S7270XXUANK1 и ядро 3.4.5

*Проект не связан с Samsung, CyanogenMod и Broadcom. Все торговые марки принадлежат их владельцам.*
