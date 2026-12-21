# CyanogenMod 10.1 (whywalk) для Samsung Galaxy Ace 3 GT-S7270 (logan)

Неофициальный порт CyanogenMod 10.1 (Android 4.2.2) для **Samsung Galaxy Ace 3 GT-S7270**
(logan, SoC Broadcom BCM21664, стоковое ядро Samsung 3.4.5). Проект **whywalk**:
красная птица, подлетающая на ветку, в бутлого и статических обоях.

- Сборка: `cm_logan-eng`
- Устройство: **только GT-S7270 (logan)**. Не подходит для GT-S7272/7275/других ревизий.
- Стабильная версия: **v8** — https://github.com/danyka64557/cyanogenmod-logan/releases/tag/v8-wifi

## Скачать стабильную сборку (v8)

Готовый проверенный образ лежит в разделе [Releases](../../releases/latest):
`cm-10.1-20261221-UNOFFICIAL-logan.zip` (179 330 580 Б)

```
md5     f791d5165fe4383473b2534a5029b8b5
sha256  db72925ea49d9e89b5e1892d2d7738a5df035e517fb31ae9be5ef62d4d6dd5b8
```

## Что проверено на устройстве

- Загрузка и графический интерфейс; GPU VideoCore IV (GLES 1.1/2.0, EGL 1.4, аппаратные gralloc/HWC).
- Звук (ALSA: `alsa.conf`, фильтры BCM в вендорке).
- Камера (открытие, определяется 2 камеры) и медиа: `mediaserver` стабилен, OMX-компоненты
  (21 шт.) загружаются, mp3 декодируется через `OMX.brcm.audio.mp3.decoder`.
- Wi-Fi (v8): драйвер `dhd.ko`, `wlan0`/`p2p0`, `wpa_supplicant`, сканирование сетей работает.
- StrictMode: убраны красные полосы при разблокировке (`persist.sys.strictmode.disable=true`).
- Датчики: `sensord` работает, 4 hw-датчика + fusion, акселерометр отдаёт реальные значения.
- GPS-демон: `gpsd`/`glgps` запускаются, `RpcCallbacks connected`, NTP инжектится.
- Bluetooth (конфиг проверен на устройстве вручную): включается, имя «Galaxy Ace 3»,
  MAC `5C:3C:27:76:8F:DD`.
- APN/SPN: файлы из стока (`apns-conf.xml`, `spn-conf.xml`) подключены в вендорке.

## Что исправлено в исходниках `main` (в zip v8 не входит)

Эти изменения лежат в репозитории; чтобы получить их в прошивке, нужна пересборка `mka bacon`.

- **Bluetooth**: `bt_vendor.conf` (`UartPort = /dev/ttyS0`, прошивка
  `BCM4330B1_002.001.003.0967.1173.hcd` в `/system/bin/`) и `libbt_vndcfg_ace3.txt`
  (`BOARD_BLUEDROID_VENDOR_CONF`).
- **APN/SPN**: копирование `apns-conf.xml` и `spn-conf.xml` в `system/etc` через `logan-vendor.mk`.
- **RIL/связь**: в `SamsungBCMRIL` добавлен Samsung-совместимый `dial()` (доп. `writeInt(0)`
  после `clirMode`) и OEM-команда `BRCM 0x00 0x30` при подключении RIL (SIM0 для данных).
- **Камера/видео**: добавлены недостающие блобы `libseccameracore.so`, `libseccameraeffect.so`,
  `libseccamera_jni.so`, `libsecmediarecorder_jni.so`, `libSR_AudioIn.so`.
- **Оптимизация**: удалены live wallpapers, `VideoEditor`, `Email2`, `Exchange2`, `DSPManager`,
  `CMWallpapers`, `CMUpdater`, `Development`, `BasicDreams`; увеличены куча Dalvik
  (`heapstartsize=8m`, `heapgrowthlimit=96m`, `heapsize=256m`, `heapminfree=2m`, `heapmaxfree=8m`,
  `dexopt-flags=m=y`), убран `ro.zygote.disable_gl_preload=true`, `ro.HOME_APP_ADJ=1`;
  перенастроен `interactive` (`hispeed_freq=999999`, `go_hispeed_load=80`,
  `above_hispeed_delay=20000`, `min_sample_time=50000`, `timer_rate=20000`);
  `read_ahead_kb=1024`, `nr_requests=256`; исправлены права `/proc/LinuStoreIII/ril_prop`.
- **whywalk**: анимированный бутлого 480x800 (20 fps, 66 кадров) и обои 960x800
  с красной птицей на ветке; генератор — `device/samsung/bcm-common/bootanimation/gen_bootanimation.py`.

Патчи для дерева CM 10.1 лежат в `patches/` (см. `patches/README.md`).

## Не проверялось / ограничения

- **SIM/RIL**: SIM по-прежнему определяется как `ABSENT`; звонки, SMS и мобильный интернет
  не проверены. Диагностика и RIL dial-фикс — в `docs/findings.md` (п. 36).
- GPS-фикс координат на улице, запись видео/фронтальная камера, Bluetooth-спаривание/гарнитура,
  Wi-Fi Direct-соединение.
- Сборка `eng`: включены `adb root` и `ro.debuggable=1`; SELinux в ядре отключён.
- Прошивка неофициальная (UNOFFICIAL), используй на свой риск.

## Установка (через TWRP)

Перед началом сделай **Nandroid-бэкап** (обязательно разделы **efs** и **modem** — там IMEI).

1. Загрузи телефон в TWRP (3.0.2 проверено).
2. Wipe → Advanced Wipe: `Dalvik/ART Cache`, `Cache`, `System`, `Data`.
   **Не трогай `EFS` и `Modem`.**
3. Install → выбери `cm-10.1-20261221-UNOFFICIAL-logan.zip`.
4. Reboot → System. Первая загрузка ~40–180 с.

Образ обновляет только `/boot` и `/system`; `/efs`, `/modem` и recovery не затрагиваются.

## Сборка из исходников

В репозитории лежат конфигурация устройства, патчи и журнал разработки:

- `device/samsung/logan/` — `BoardConfig.mk`, `cm.mk`, `full_logan.mk`, `ramdisk/init.hawaii_ss_logan.rc`
- `device/samsung/bcm-common/` — `BoardConfigCommon.mk`, `loganxx.mk`, `bluetooth/`,
  `bootanimation/`, `overlay/`, `ril/`, общие конфиги
- `vendor/samsung/logan/` — `logan-vendor.mk`, `BoardConfigVendor.mk`
  (проприетарные блобы из стока в репозиторий не выкладываются — их нужно извлечь из своей стоковой прошивки)
- `patches/` — правки `vendor/cm`, `build/target/product` и `frameworks/base` (обои)
- `docs/findings.md` — подробный журнал: что не работало и как починено

Сборка (Ubuntu 14.04 в Docker, обязательно `LANG=C.UTF-8`):

```bash
. build/envsetup.sh
lunch cm_logan-eng
mka -j8 bacon
```

Перед сборкой:

```bash
# применить патчи из patches/
cp device/samsung/bcm-common/bootanimation/whywalk-bootanimation-480.zip \
   vendor/cm/prebuilt/common/bootanimation/480.zip
# удалить старый build.prop и старые APK удалённых пакетов
rm -f out/target/product/logan/system/build.prop
```

При изменении `PRODUCT_PROPERTY_OVERRIDES` удаляй `out/target/product/logan/system/build.prop`
перед сборкой — иначе `build.prop` не перегенерируется.

## Благодарности

- CyanogenMod Team — CM 10.1
- Samsung / Broadcom — стоковая прошивка S7270XXUANK1 и ядро 3.4.5

*Проект не связан с Samsung, CyanogenMod и Broadcom. Все торговые марки принадлежат их владельцам.*
