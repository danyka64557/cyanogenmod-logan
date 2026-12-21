# Журнал экспериментов (findings)

## 2026-12-20 — старт проекта

### Окружение
- Linux x86_64, 112 ГБ свободно на /home, 7.5 ГБ RAM, 8 ядер (nproc=8)
- git 2.56.0, repo 2.x (/usr/bin/repo), docker, gh (не залогинен), aria2c
- python2 отсутствует (понадобится контейнер для тулчейна Gecko/Gaia)

### Что сделано
1. Клон `mozilla-b2g/B2G` → `b2g-src/`, `mozilla-b2g/b2g-manifest` → `manifests/`.
2. Клон ядра `vasby77/android_kernel_samsung_loganxx` (ветка cm-11.0, 747 МБ рабочее дерево).
3. Созданы локальные bare-репозитории в `local-repos/`:
   - `device_samsung_logan.git` (наше device-дерево, скелет готов)
   - `kernel_samsung_logan.git` (ядро, cm-11.0)
   - `vendor_samsung_logan.git` (скелет под блобы, ждёт дамп из телефона)
4. Локальный репозиторий манифестов `local-manifests/` с `logan.xml`
   (включает `base-jb.xml`, remote `loganlocal` → file:// в local-repos).
5. Патч `b2g-src/config.sh`: добавлен case `logan` (DEVICE=PRODUCT_NAME=logan).
6. Запущен `./config.sh -j 8 logan` (repo init + repo sync) в фоне.

### Проблемы и решения (все воспроизведены и починены)

| # | Симптом | Причина | Решение |
|---|---|---|---|
| 1 | git пытается спросить пароль, всплывает окно ksshaskpass «Password for 'https://danyka1234@github.com'» | askpass-окружение + отказ сервера (401 у несуществующих/приватных репо); источник строки `danyka1234` в конфиге git не найден (проверены ~/.gitconfig, системный конфиг, credential.helper, .git-credentials — чисто) | Все сетевые git-команды идут через `tools/gitx` (GIT_TERMINAL_PROMPT=0, GIT_ASKPASS=/bin/false). Аккаунт пользователя: **danyka64557** |
| 2 | `repo init`: «revision master in manifests not found» | Манифесты были склонированы `--depth 1` → shallow-цепочка; git 2.56 отклоняет обновление shallow refs («shallow roots are not allowed to be updated») | `git fetch --unshallow` в `manifests/` и `local-manifests/`, затем чистка `.repo` и повторный init |
| 3 | `repo init`: «no remote for project platform/prebuilts/clang/...» | В `logan.xml` не был объявлен `<default>` (у рабочих манифестов он есть) | `<default remote="aosp" revision="refs/tags/android-4.3_r2.1" sync-j="4"/>` в logan.xml |
| 4 | JB-манифесты используют `remote="caf"` = `git://codeaurora.org` (мёртв с ~2021) | CodeAurora закрыт | Дефолтный remote переключён на `aosp` (android.googlesource.com), тег android-4.3_r2.1 существует |
| 5 | `git://github.com/` не работает (GitHub отключил протокол в 2022) | — | `git config --global url."https://github.com/".insteadOf "git://github.com/"` ✅ |
| 6 | `config.sh` не знает устройство `logan` → usage + exit -1 | — | Добавлена case-ветка `logan` в config.sh ✅ |
| 7 | `file://` URL с пробелами в пути («Проект по умолчанию») | риск | Проверено `git ls-remote` — работает |
| 8 | `repo init`: «--manifest-url option and URL argument both specified» | в config.sh `$GITREPO` без кавычек → URL рвался по пробелам пути | (а) репозитории перенесены в `/home/daniel/fxos-logan-refs/` (без пробелов), (б) `"$GITREPO"` в кавычках в config.sh ✅ |
| 9 | `repo sync` упал: `RPC failed; curl 56/92` (обрывы на больших репо), 9 проектов в списке ошибок | нестабильная сеть + HTTP/2 (curl 92 CANCEL) | `git config --global http.version HTTP/1.1`, `http.postBuffer 524288000`, lowSpeed-лимиты; `-j 8` → `-j 4`; повтор (repo resume) ✅ |
| 10 | `apitrace: couldn't find remote ref refs/heads/master` | апстрим-проект переименовал ветку `master`→`main` (2021+) | в локальном `base-jb.xml`: revision `master`→`main` ✅ |
| 11 | `prebuilts/gcc/*4.9: couldn't find remote ref refs/heads/aosp-new/master` | ветка `aosp-new` существовала только на мёртвом codeaurora-зеркале | revision → `master` (проверено: есть и на googlesource, и 4.9-тулчейн существует) ✅ |
| 12 | `repo sync -o`: «no such option: -o» | в этой версии repo нет `-o` (это старый флаг) | нужен `-c/--current-branch` ✅ |
| 13 | `prebuilts/tools` — fetch раздувается до 24–57 ГБ (tmp_pack растёт по 18 МБ/с, диск на грани), «Unable to remote fetch project» | googlesource отдаёт репозиторий со всеми ~5794 тегами + полной историей; даже `--depth=1` по всем тегам = десятки ГБ (теги пишутся в конце fetch — любой обрыв = потеря пачки) | **решение: локальное зеркало** — `git init --bare local-repos/prebuilts-tools.git` + `fetch --depth=1` только тега `android-4.3_r2.1` (84 МБ, секунды); в `base-jb.xml` проект переключён на `remote="loganlocal"`; объявление remote перенесено **выше** `<include>` (repo требует объявления до использования); старые неполные git-каталоги проекта удалены ✅ |
| 14 | `pkill -f` убивал собственную shell-команду (exit 137) — паттерн совпал с её cmdline | pkill матчит по полной командной строке, включая саму оболочку | убивать процессы по PID из `ps -o pid= -C git` вместо pkill-паттернов ✅ |
| 15 | Подключение shallow-зеркала через `remote="loganlocal"` → `rejected refs/tags/... because shallow roots are not allowed to be updated`, checkout падает | repo при fetch из shallow-репозитория отказывается обновлять теги (shallow-корни нельзя присоединять к истории) | проект **исключён из манифеста**; файлы из зеркала распакованы напрямую: `git archive android-4.3_r2.1` из зеркала → `tar -x` в `b2g-src/prebuilts/tools` (112 МБ). Сборке нужна только рабочая копия, не git-история ✅ |
| 16 | `error parsing manifest: not well-formed (invalid token): line 124` | в XML-комментарии использовал `--git-dir` — двойной дефис **запрещён внутри XML-комментариев** | переписал комментарий без `--`; добавил проверку `python3 ET.parse` всех манифестов перед коммитом ✅ |
| 17 | `docker build` Ubuntu 16.04: `Unable to locate package libmultilib-dev` и `android-sdk-libsparse-utils` | этих пакетов нет в xenial (репозитории ещё живы, apt update ок) | `libmultilib-dev` → убран (есть `gcc-multilib`/`g++-multilib`); `android-sdk-libsparse-utils` → `android-tools-fsutils` (simg2img/img2simg) ✅ |
| 18 | В контейнере `./build.sh: Permission denied`, хотя на хосте `rwxr-xr-x` | **SELinux** на Fedora не даёт контейнеру исполнять файлы из bind-mount (label домена) | запуск с `--security-opt label=disable` ✅ |
| 19 | `.config: line 2: $'\320\277...': command not found` | `config.sh` писал `GECKO_OBJDIR=$PWD/...` без кавычек, а путь проекта содержит пробелы («Проект по умолчанию») | в config.sh: `echo "GECKO_OBJDIR=$PWD/objdir-gecko"` (кавычки); существующий `.config` исправлен sed'ом ✅ |
| 20 | `logan-vendor.mk:5: *** multiple target patterns` | автогенерация: после `PRODUCT_COPY_FILES +=` забыт `\`, make склеил все строки в одно правило; плюс `$(LOCAL_PATH)` в контексте vendor указывает не туда | блок перегенерирован: 898 строк, абсолютные пути `vendor/samsung/logan/proprietary/...`, валидная цепочка `\` ✅ |
| 21 | `*** stopping. You are using version 4.1 of make. Android can only be built by versions 3.81 and 3.82` | AOSP 4.3 жёстко проверяет версию make, в xenial только 4.1 | в Dockerfile: сборка **GNU make 3.82** из исходников в `/usr/local/bin` (он в PATH раньше системного) ✅ |
| 22 | `make: *** No rule to make target 'emulator-jb'` | `build.sh` передаёт **все** аргументы в make (`make $MAKE_FLAGS $@`); устройство задаётся не аргументом, а `.config` (после `config.sh logan`) | запускать просто `./build.sh`; аргументы вроде `gecko` — это make-цели, а не имена устройств ✅ |

### Решения по версиям
- База AOSP: **base-jb** (4.3_r2.1 форк Mozilla) — под блобы стока 4.2.2
- Gecko: `b2g44_v2_5` (Firefox OS 2.5), запасные: b2g48_v2_6, b2g37_v2_2
- Gaia: `v2.5` (в манифесте base.xml сейчас master — уточнить при сборке Gecko)
- Ядро: vasby77 cm-11.0 (Android 4.4-era, ближе всех к JB-базе)

### Ключевые ресурсы (подтверждены живыми)
- github.com/mozilla-b2g/{B2G, b2g-manifest, platform_build, gecko-b2g, gaia, rilproxy} — ✅ `git ls-remote`
- github.com/vasby77/android_kernel_samsung_loganxx — ✅ ветки cm-11.0…cm-14.1
- github.com/Wesley09/android_device_samsung_logands (S7272, cm-13.0) — ✅
- Wesley09/android_kernel_samsung_loganxxxxx — ⚠️ ls-remote падал (возможно, приватный/удалённый)
- TWRP 3.0.2 S7270: XDA 3452562 (оригинал — 4PDA, автор jemmini)
- CM13 jenkins для LOGANXX: jenkins.sandpox.org/job/LOGANXX_CM13.0 (из XDA)

### Фаза 0b — телефон подготовлен ✅ (2026-12-20)

- **TWRP 3.0.2 (Jemmini)** прошит через `heimdall flash --RECOVERY recovery.img --no-reboot`
  (файл: /home/daniel/fxos-logan-refs/downloads/recovery.img, SHA256 `427548fc…eae81e`)
- **Полный Nandroid-бэкап** (2.9 ГБ, 8 разделов: boot/cache/data/efs/modem/recovery/system/system_image)
  → скопирован на ноутбук в `backup/2026-12-20--03-58-16_JDQ39.S7270XXUANK1/`,
  **все md5 проверены — OK**. Восстановление стока = TWRP → Backup/Restore (Odin не нужен).
- **Дамп системы** → `blobs/system-dump.tgz` (172 МБ) распакован в `blobs/`:
  lib 247 МБ, framework 68 МБ, etc/bin по 9 МБ.
- **Критичные блобы подтверждены:**
  - Графика: `lib/hw/gralloc.hawaii.so`, `lib/hw/hwcomposer.hawaii.so`, `lib/libEGL.so`,
    `lib/libGLESv1_CM.so`, `lib/libGLESv2.so` (VideoCore IV) — **MVP обеспечит**
  - Модем (фаза 4): `libril.so`, `libbrcm_ril.so`, `libsecril-client.so`, `libreference-ril.so`
- **Особенность:** `/system/build.prop` содержит `ro.build.display.id=omni_logan-userdebug 6.0.1 …
  eng.root.20160619 test-keys` при `ro.build.version.release=4.2.2` и инкрементале `S7270XXUANK1` —
  телефон ранее модифицировали (OmniROM-дерево), «чистый сток» с завода не восстановлен.
  Идентификаторы: `ro.product.name=loganxx`, `ro.product.board=hawaii` (BCM21664 = Hawaii).
- Root Android НЕ понадобился — TWRP-шелл и так root.

### Фаза 1 — исходники синхронизированы ✅ (2026-12-20)

- `repo sync` завершён успешно (`CONFIG_EXIT=0`), **все 125 managed-проектов + .config записан**:
  `DEVICE=logan`, `PRODUCT_NAME=logan`, `MAKE_FLAGS=-j10`, `GECKO_OBJDIR=.../objdir-gecko`
- Итоговый объём `.repo` ~110 ГБ, свободно 69 ГБ
- **Особый случай — `prebuilts/tools`**: googlesource отдаёт его с ~5794 тегами,
  обычный fetch раздувался до 24–57 ГБ и умирал. Решение: локальное shallow-зеркало
  (`/home/daniel/fxos-logan-refs/local-repos/prebuilts-tools.git`, тег `android-4.3_r2.1`,
  84 МБ) + распаковка файлов в `b2g-src/prebuilts/tools` (112 МБ) без git-истории.
  Проект исключён из манифеста — сборке нужны только файлы.
- Ключевые каталоги проверены: gecko, gaia, system/core, все тулчейны, device/kernel/vendor

### Следующие шаги
1. Смоук-тест сборки: сначала emulator-jb (проверка тулчейна/Python2), потом logan.
2. Сборка ядра logan (kernel/samsung/logan).
3. Первая сборка образа logan → прошивка через TWRP → чтение логов.
| 23 | `gaia: make[1]: *** [b2g_sdk] Error 127`: `wget: command not found`, а скачивание URL — 404 | я убрал wget из образа; а Mozilla удалила ночники B2G 2015-03-05 (`ftp.mozilla.org/.../b2g-39.0a1.multi.linux-x86_64.tar.bz2` → 404) | файл найден в **Web Archive** (`web.archive.org/web/20160406033553id_/http://ftp.mozilla.org/...`), 100 МБ, распакован в `gaia/b2g_sdk/39.0a1-2015-03-05-16-02-02/`. Критично: Makefile сверяет URL из `.b2g.url` внутри каталога — без совпадения **сносит каталог и снова качает**; записал точный URL в `.b2g.url` ✅ |
| 24 | В контейнере xpcshell: `error while loading shared libraries: libdbus-glib-1.so.2` | SDK 2015 года (desktop b2g, Firefox 39) тянет GTK2/dbus/alsa/xt | в Dockerfile добавлены `libdbus-glib-1-2`, `libgtk2.0-0`, `libasound2`, `libxt6`; `xpcshell --version` → `JavaScript-C39.0a1` ✅ |
| 25 | Первая сборка `mka bacon`: `No rule to make target vendor/cm/proprietary/Term.apk` | `vendor/cm/get-prebuilts` качает Term.apk с мёртвого `jackpal.github.com` (нет DNS) | строки копирования Term.apk/libjackpal-androidterm4.so закомментированы в `vendor/cm/config/common.mk` (на загрузку не влияет); сборка продолжена ✅ |
| 26 | `api-stubs-timestamp`: 91 ошибка `unmappable character for encoding ASCII` в javadoc (`View.java`, `R.java`) | в контейнере локаль `C`, `file.encoding=ANSI_X3.4-1968` | контейнер запускать с `-e LANG=C.UTF-8` (в образе есть `C.UTF-8`) → `file.encoding=UTF-8`; WebKit и пр. переиспользованы ✅ |
| 27 | `ota_from_target_files`: `KeyError: '/system'` при упаковке zip | `TARGET_RECOVERY_FSTAB` — это официальный CWM-формат (`mount_point fs_type device`), а не fs_mgr-фstab | создан `device/samsung/bcm-common/ramdisk/recovery.fstab` (mount point первым; p5 boot, p6 recovery, p7 modem, p15 efs, p16 cache, p17 system, p19 data, mmcblk1p1 sdcard), `TARGET_RECOVERY_FSTAB` указывает на него; boot-ramdisk по-прежнему использует `fstab.hawaii_ss_logan` ✅ |
| 28 | Сборка завершена: `cm-10.1-20261220-UNOFFICIAL-logan.zip` (178.8 МБ, 21:26/02:26) | `-e LANG=C.UTF-8`, `mka -j8 bacon` | копия в `cyanogenmod-logan/out-cm10.1-logan.zip`; в zip только `/system`+`boot.img`, `/data` и `/efs` не трогаются; `default.prop`: `ro.adb.secure=0`, `persist.sys.usb.config=mtp,adb`; в system есть `libbrcm_ril.so`, `audio_policy.hawaii.so`, `dhd.ko`, wifi firmware, keylayouts, `vold.fstab`; `ro.product.board=hawaii`, `ro.telephony.ril_class=SamsungBCMRIL` |
| 29 | Звук не работал: `AudioHardwareALSA`: `Cannot access file /system/usr/share/alsa/alsa.conf`, `Invalid CTL hw:00`, PCM open fails | в `vendor/samsung/logan/proprietary` не попали 4 файла из стока (не было каталога `usr/`): `/system/usr/share/alsa/alsa.conf`, `/system/usr/lib/alsa-lib/{libasound_module_pcm_bcmfilter,libbcm_hp_filter,libbcm_test_filter}.so` (stock `/usr/share/alsa/alsa.conf` 8967 B md5 1a80dc4d..., `/usr/lib/alsa-lib/*.so`; `etc/asound.conf` совпадал со стоком) | извлечено `debugfs` из `backup/.../system_image.emmc.win` в `vendor/samsung/logan/proprietary/usr/...`, добавлено в `logan-vendor.mk` (4 строки `PRODUCT_COPY_FILES`), копии в `blobs/usr/...`; пересборка v3 запущена 09:39; готово 09:43, `BUILD_RC=0`, zip 178 837 142 Б md5 `730e338b5803f0eaf0b436b93dc8dd05`, копия `cyanogenmod-logan/out-cm10.1-logan-v3-alsa.zip`; в zip есть все 4 файла (удобный тест после прошивки: `ls /system/usr/share/alsa /system/usr/lib/alsa-lib`, в logcat не должно быть `Cannot access file /system/usr/share/alsa/alsa.conf`) |
| 30 | Нет значка/приложения камеры: `disabledComponents: com.android.camera.CameraLauncher` | `DisableCameraReceiver` выполнился на первом BOOT_COMPLETED, когда mediaserver падал (OMX) → `Camera.getNumberOfCameras()` вернул 0 → отключил alias камеры и сам себя (one-shot) | `pm enable com.android.gallery3d/com.android.camera.CameraLauncher` → enabled; после фикса OMX камера открывается (`CameraHAL initDefaultParameters`, 2 камеры). На чистой data-разделке больше не отключится |
| 31 | mediaserver падает при любом OMX/AwesomePlayer (лаги, камера/звук отваливаются): `SIGSEGV at deadbaad`, стек `OMX_Init→PopulateComponentRoles→OMX_FreeHandle→OMX_BaseVideoEncAsync::componentDeInit` | в `vendor/.../proprietary/lib` были 8 кодек-библиотек, не попавших в `logan-vendor.mk` (dlopen, не NEEDED): `libmpeg4_enc_sp.so`, `libh264_dec_hp.so`, `libh264_dummy_enc.so`, `libh263_dummy_enc.so`, `libaac_enc_dummy.so`, `libmp3_enc_dummy.so`, `libsomxcore.so`, `libtinyalsa.so` (+`libdrmdecrypt.so`). С `debug.brcm.omx.core.log=5`: `componentInit: FATAL cannot load <libmpeg4_enc_sp.so>` → componentInit fail → незаинициализированные поля 0x674..0x680 → free(garbage) в deInit | добавил 9 строк в `logan-vendor.mk`, файлы есть в `proprietary/lib`; на устройство залиты в `/system/lib` (`adb remount`) → `OMX_Init` проходит все 21 компонент, mpeg4 encoder OK, mediaserver PID стабилен, Apollo+mp3 декодируется через `OMX.brcm.audio.mp3.decoder`, камера открывается; пересборка v4 запущена |
| 32 | При разблокировке экрана по краям мелькают красные полосы (20px рамка) | Это **StrictMode flash** (`StrictModeFlash.java` рисует красную рамку 20px по 4 краям при нарушении StrictMode), а не GPU: сборка `eng` (`ro.build.type=eng`) → `StrictMode.conditionallyEnableDebugLogging()` принудительно включает `PENALTY_FLASH` во всех app-процессах (кроме system_server); при разблокировке launcher/SystemUI читают диск в main thread → вспышка. В dropbox куча `system_app_strictmode@*` с `StrictModeDiskReadViolation`, flags `0x98bc45` (есть 0x800 PENALTY_FLASH) | `setprop persist.sys.strictmode.disable true` (и `persist.sys.strictmode.visual false`) → в `StrictMode` `suppress=true` → политика не включается; после перезапуска процессов новые записи dropbox не появляются, слой `StrictModeFlash` скрыт (flags=0x1), на скриншотах рамки нет. Для постоянства добавлено `persist.sys.strictmode.disable=true` в `device/samsung/bcm-common/loganxx.mk` → сборка v5 |
| 33 | Wi‑Fi не включается: `wlan.driver.status=unloaded`, нет `wlan0`, `WifiStateMachine: Failed to start supplicant!` | Три причины: (1) в системе объявлена `android.hardware.wifi.direct.xml` → `mP2pSupported=true` → стартует init-сервис `p2p_supplicant`, но в CM-сборке нет `/system/bin/p2p_supplicant` (в стоке отдельный бинарник) → сервис не стартует. (2) После перевода на `wpa_supplicant` он запускался только с `-ip2p0`: в ядре `wl_cfgp2p_if_open()` возвращает `-EINVAL`, пока `wl->p2p == NULL`, а `wl_cfgp2p_init_priv()` вызывается из `wl_cfg80211_attach_post()` при open `wlan0` → `Could not set interface p2p0 flags (UP): Invalid argument`. (3) У сервиса `p2p_supplicant` нет `socket wpa_wlan0`, нужного `wpa_supplicant` для ctrl-сокета `wlan0` (init передаёт fd через `ANDROID_SOCKET_wpa_wlan0`) | В `device/samsung/logan/ramdisk/init.hawaii_ss_logan.rc`: `service p2p_supplicant /system/bin/wpa_supplicant -iwlan0 -Dnl80211 -c/data/misc/wifi/wpa_supplicant.conf -N -ip2p0 -Dnl80211 -c/data/misc/wifi/p2p_supplicant.conf -e/data/misc/wifi/entropy.bin -puse_p2p_group_interface=1`, добавлены `socket wpa_wlan0 dgram 660 wifi wifi`; из `vendor/.../etc/wifi/wpa_supplicant.conf` убран `okc=1` (wpa_supplicant 2.0 его не знает). Проверено вручную: `ip link set wlan0 up` → `ip link set p2p0 up` OK; на v8 (`f791d5165fe4383473b2534a5029b8b5`): `wlan.driver.status=ok`, `init.svc.p2p_supplicant=running`, `wlan0`/`p2p0` UP, `dumpsys wifi`: `Wi-Fi is enabled`/`DisconnectedState`, supplicant `INACTIVE`, скан возвращает сети (9 точек), `wpa_cli` отвечает на обоих сокетах |

| 34 | Bluetooth не включался: `bt_userial_vendor` не мог открыть UART, контроллер не инициализировался | libbt-vendor по умолчанию искал `/dev/ttyO1` и прошивку в `/vendor/firmware/`; на BCM4330 в logan UART — `/dev/ttyS0`, а патч-файл лежит в `/system/bin/`. Runtime-конфига `bt_vendor.conf` в образе не было | Добавлены `device/samsung/bcm-common/bluetooth/bt_vendor.conf` (`UartPort = /dev/ttyS0`, `FwPatchFilePath = /system/bin/`, `FwPatchFileName = BCM4330B1_002.001.003.0967.1173.hcd`) и `bluetooth/libbt_vndcfg_ace3.txt` (`BLUETOOTH_UART_DEVICE_PORT`, `FW_PATCHFILE_LOCATION`, `SCO_USE_I2S_INTERFACE = FALSE`) + `BOARD_BLUEDROID_VENDOR_CONF` в `BoardConfigCommon.mk`; `bt_vendor.conf` копируется в `system/etc/bluetooth/` через `device.mk`. Проверено на устройстве: BT включается (`state 12 ON`), имя «Galaxy Ace 3», MAC `5C:3C:27:76:8F:DD`; скан/спаривание/гарнитура не проверялись. В zip v8 не входит (есть в исходниках). |
| 35 | APN/SPN не из стока | В вендорке лежали `apns-conf.xml` и `spn-conf.xml`, но `logan-vendor.mk` их не копировал | Добавлены строки в `logan-vendor.mk`; на устройстве проверено совпадение со стоком (`apns-conf.xml` 253254 Б, `spn-conf.xml` 11522 Б, root:root 0644). Проверить APN/мобильный интернет не удалось — SIM не определялась. В zip v8 не входит (есть в исходниках). |
| 36 | SIM не видится: `gsm.sim.state=ABSENT`, `GET_SIM_STATUS CARDSTATE_ABSENT, num_apps=0`, `ril.MSIMM=0` | `rild` запущен (`libbrcm_ril.so`), `keyguard.no_require_sim=true`; в radio-логе `gIsSimCachedDataReady[1]:0`, `ParseGetSIMStatus: app_type:0`, `RIL_UNSOL` regState 3 (searching), `mcc:21239 mnc:16` | В `SamsungBCMRIL.java` портированы Samsung-фиксы: `dial()` с дополнительным `writeInt(0)` после clirMode (иначе исходящие звонки ломаются) и OEM-запрос `BRCM 0x00 0x30` при подключении RIL (выбор SIM0 для данных). В CM 10.1 используется `rr.mp` (не `mParcel`), MultiSIM API нет. **SIM по-прежнему ABSENT** — причина не подтверждена (карта/слот/модем); нужен тест с заведомо рабочей SIM и свежий `logcat -b radio`. Фикс не собран и не проверен в образе. |
| 37 | Датчики | — | `sensord` работает; `dumpsys sensorservice`: 4 hw-датчика + fusion, акселерометр отдаёт реальные значения. |
| 38 | GPS | — | `gpsd`/`glgps` запущены, `RpcCallbacks connected`, NTP инжектится; фикса координат в помещении не было — проверять на улице. |
| 39 | Сильные лаги | Активный live wallpaper `FallWallpaper` (`com.android.wallpaper`, PSS ~9.5 МБ) и оставшийся Torch; маленькая Dalvik-куча (32 МБ), частый опрос interactive (`timer_rate 2 мс`, `hispeed_freq 666 МГц`), `read_ahead_kb 128`; лишние APK в памяти/автозапуске | В исходниках (не собрано): удалены live wallpapers, `VideoEditor`, `Email2`, `Exchange2`, `DSPManager`, `CMWallpapers`, `CMUpdater`, `Development`, `BasicDreams` (правки в `vendor/cm/config/{common,common_full}.mk` и `build/target/product/{core,generic_no_telephony}.mk` — фильтровать `PRODUCT_PACKAGES` в `loganxx.mk` нельзя, inherited-пакеты резолвятся позже); Dalvik: `heapstartsize=8m`, `heapgrowthlimit=96m`, `heapsize=256m`, `heapminfree=2m`, `heapmaxfree=8m`, `dexopt-flags=m=y`, `ro.HOME_APP_ADJ=1`, убран `ro.zygote.disable_gl_preload=true`; interactive: `hispeed_freq=999999`, `go_hispeed_load=80`, `above_hispeed_delay=20000`, `min_sample_time=50000`, `timer_rate=20000`; `read_ahead_kb=1024`, `nr_requests=256`; `chown radio radio /proc/LinuStoreIII/ril_prop`. После удаления пакетов чистить старые APK/odex из `out/.../system/app`. Патчи — в `patches/`. |
| 40 | Бутлого и обои whywalk | — | `device/samsung/bcm-common/bootanimation/gen_bootanimation.py` (PIL, 2x supersampling) генерирует `whywalk-bootanimation-480.zip` (480x800, 20 fps, 66 кадров: part0 42 — полёт, посадка, складывание крыльев, текст «whywalk»; part1 24 — петля с покачиванием и миганием) и обои 960x800. Бутлого положено в `vendor/cm/prebuilt/common/bootanimation/480.zip`; обои — в `frameworks/base/core/res/res/drawable-nodpi/default_wallpaper.jpg` (оверлей `drawable-nodpi` в `device/.../overlay` в framework-res не попал — проверено по sha1). В zip v8 не входит. |
| 41 | Камера/видео | В `logan-vendor.mk` не хватало блобов из стока | Добавлены `libseccameracore.so`, `libseccameraeffect.so`, `libseccamera_jni.so`, `libsecmediarecorder_jni.so`, `libSR_AudioIn.so` из `vendor/samsung/logan/proprietary/lib`. Запись видео не проверялась. |
| 42 | Публикация | Сборка v9 остановлена по просьбе; новый zip не выпускался | В `main` выложены исходники стабильной ветки (фиксы 34–41, патчи, whywalk-ассеты, журнал), релиз `v8-wifi` помечен как стабильная сборка. Проверенный zip: `cm-10.1-20261221-UNOFFICIAL-logan.zip` (sha256 `db72925ea49d9e89b5e1892d2d7738a5df035e517fb31ae9be5ef62d4d6dd5b8`). Изменения 34–41 в zip v8 не входят — для их получения нужна пересборка `mka bacon`. |
