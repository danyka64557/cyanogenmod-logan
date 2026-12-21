# CyanogenMod 10.1 для Samsung Galaxy Ace 3 GT-S7270 (logan)

Неофициальная сборка CyanogenMod 10.1 (Android 4.2.2) для **Samsung Galaxy Ace 3 GT-S7270**
(logan, SoC Broadcom BCM21664, стоковое ядро Samsung 3.4.5).

- Сборка: `cm_logan-eng`
- Версия: `10.1-20261221-UNOFFICIAL-logan`
- Устройство: **только GT-S7270 (logan)**. Не подходит для GT-S7272/7275/других ревизий.

## Скачать

Готовый образ лежит в разделе [Releases](../../releases/latest):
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
- Wi-Fi: драйвер `dhd.ko` загружается, поднимаются `wlan0` и `p2p0`, `wpa_supplicant` работает,
  сканирование сетей возвращает точки доступа. Подключение к своей сети проверь в Настройках.
- Убраны красные полосы StrictMode (`persist.sys.strictmode.disable=true`).

## Не проверялось / ограничения

- Звонки, SMS, мобильный интернет (RIL-библиотеки в образе, но не тестировались).
- Bluetooth, GPS, датчики, Wi-Fi Direct-соединение, запись видео/фронтальная камера.
- Сборка `eng`: включены `adb root` и `ro.debuggable=1`; SELinux в ядре отключён.
- Прошивка тестовая (UNOFFICIAL), используй на свой риск.

## Установка (через TWRP)

Перед началом сделай **Nandroid-бэкап** (обязательно разделы **efs** и **modem** — там IMEI).

1. Загрузи телефон в TWRP (3.0.2 проверено).
2. Wipe → Advanced Wipe: `Dalvik/ART Cache`, `Cache`, `System`, `Data`.
   **Не трогай `EFS` и `Modem`.**
3. Install → выбери `cm-10.1-20261221-UNOFFICIAL-logan.zip`.
4. Reboot → System. Первая загрузка ~40–180 с.

Образ обновляет только `/boot` и `/system`; `/efs`, `/modem` и recovery не затрагиваются.

## Сборка из исходников

В репозитории лежат конфигурация устройства и журнал разработки:

- `device/samsung/logan/` — `BoardConfig.mk`, `cm.mk`, `full_logan.mk`, `ramdisk/init.hawaii_ss_logan.rc`
- `device/samsung/bcm-common/` — `BoardConfigCommon.mk`, `loganxx.mk`, общие конфиги
- `vendor/samsung/logan/` — `logan-vendor.mk`, `BoardConfigVendor.mk`
  (проприетарные блобы из стока в репозиторий не выкладываются — их нужно извлечь из своей стоковой прошивки)
- `docs/findings.md` — подробный журнал: что не работало и как починено

Сборка (Ubuntu 14.04 в Docker, обязательно `LANG=C.UTF-8`):

```bash
. build/envsetup.sh
lunch cm_logan-eng
mka -j8 bacon
```

При изменении `PRODUCT_PROPERTY_OVERRIDES` удали `out/target/product/logan/system/build.prop`
перед сборкой — иначе `build.prop` не перегенерируется.

## Благодарности

- CyanogenMod Team — CM 10.1
- Samsung / Broadcom — стоковая прошивка S7270XXUANK1 и ядро 3.4.5

*Проект не связан с Samsung, CyanogenMod и Broadcom. Все торговые марки принадлежат их владельцам.*
