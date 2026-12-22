# Патчи для дерева CyanogenMod

Репозиторий содержит device/vendor-часть портов. Следующие изменения вносятся в дерево CM
(поверх `repo sync`):

| Файл | Куда применять | Что меняет |
| --- | --- | --- |
| `vendor-cm-config.patch` | CM 10.1: `git -C vendor/cm apply ../../patches/vendor-cm-config.patch` | комментарий про Term.apk (пребилд `vendor/cm/proprietary/Term.apk` недоступен) |
| `vendor-cm-config-cm102-term.patch` | CM 10.2: `git -C vendor/cm apply ../../patches/vendor-cm-config-cm102-term.patch` | то же самое для дерева CM 10.2 |

Остальные компоненты (`frameworks/base`, `build`) не изменяются: бутлого и обои — оригинальные
CyanogenMod 10.1 (для logan); для hllte (CM 10.2) дерево также собирается без правок
`frameworks`/`build`.
