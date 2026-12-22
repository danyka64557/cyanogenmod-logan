# Патчи для дерева CyanogenMod 10.1

Репозиторий содержит device/vendor-часть порта. Следующее изменение вносится в дерево CM 10.1
(поверх `repo sync` ветки `cm-10.1`):

| Файл | Куда применять | Что меняет |
| --- | --- | --- |
| `vendor-cm-config.patch` | `git -C vendor/cm apply ../../patches/vendor-cm-config.patch` | комментарий про Term.apk (пребилд `vendor/cm/proprietary/Term.apk` недоступен) |

Остальные компоненты (`frameworks/base`, `build`) не изменяются: бутлого и обои — оригинальные
CyanogenMod 10.1.
