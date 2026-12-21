# Патчи для дерева CyanogenMod 10.1

Репозиторий содержит device/vendor-часть порта. Следующие изменения вносятся в дерево CM 10.1
(поверх `repo sync` ветки `cm-10.1`):

| Файл | Куда применять | Что меняет |
| --- | --- | --- |
| `vendor-cm-config.patch` | `git -C vendor/cm apply ../../patches/vendor-cm-config.patch` | удаление лишних пакетов (`Development`, `DSPManager`, `CMWallpapers`, `CMUpdater`, live wallpapers, `VideoEditor`, `Email2`, `Exchange2`, `BasicDreams`), комментарий про Term.apk |
| `build-target-product.patch` | `git -C build apply ../patches/build-target-product.patch` | `BasicDreams` из `core.mk`, `Email2`/`Exchange2` из `generic_no_telephony.mk` |
| `frameworks-base-wallpaper.patch` | `git -C frameworks/base apply ../../patches/frameworks-base-wallpaper.patch` | замена `core/res/res/drawable-nodpi/default_wallpaper.jpg` на обои whywalk 960x800 |

Дополнительно вручную:

```bash
cp device/samsung/bcm-common/bootanimation/whywalk-bootanimation-480.zip \
   vendor/cm/prebuilt/common/bootanimation/480.zip
```

Почему удаление пакетов сделано в `vendor/cm/config` и `build/target/product`, а не в
`device/samsung/bcm-common/loganxx.mk`: `PRODUCT_PACKAGES` из inherited-product makefile
резолвится позже, поэтому `$(filter-out ...)` в `loganxx.mk` не видит пакеты из `common.mk` /
`common_full.mk` / `core.mk`.

После изменения состава пакетов удали старые APK/odex из
`out/target/product/logan/system/app` и `system/build.prop` перед сборкой.
