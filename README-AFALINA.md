# usb-vhci для AltLinux: драйвер виртуального USB-хоста (VHCI) для ядер p11

Клон gear-репозитория ALT `https://git.altlinux.org/gears/u/usb-vhci.git`.
Ветка **`afalina`** = тег ALT `1.15-alt2` + наши коммиты:

- исправления сборки на ядрах 6.x прямо в исходниках (`usb-vhci-hcd.c`,
  `usb-vhci-iocifc.c`): `struct class` без поля `owner` (ядро 6.4+),
  `remove()` у `platform_driver` возвращает void (6.11+), `put_user` на
  элемент массива вместо массива;
- `ccflags-y += $(EXTRA_CFLAGS)` в `Makefile` и `test/Makefile`: kbuild
  6.15+ не читает `EXTRA_CFLAGS`, без этого на 6.18 не находится
  `linux/usb-vhci.h`;
- spec `.gear/usb-vhci-vhci_hcd.spec`: кроме `kernel-source-usb-vhci`
  собирает готовые модули `kernel-modules-usb-vhci-6.12` и
  `kernel-modules-usb-vhci-6.18`, `Release: alt2.afalina<N>`;
- `update-sources.sh` и этот файл.

Зачем форк: в ALT пакет есть только до p10 (последняя сборка 2020 года),
в p11 нет ни исходников, ни модулей, а старый код на ядрах 6.x не
собирается. Upstream (sourceforge, vhci_hcd) не развивается с 2016 года.

Ветки ALT (`sisyphus`, `p10`) не трогаем, все правки только в `afalina`.

## Что даёт пакет

| Пакет | Содержимое |
|---|---|
| `kernel-modules-usb-vhci-6.12` | `usb-vhci-hcd.ko`, `usb-vhci-iocifc.ko` в `/lib/modules/<ядро 6.12>/misc` (ядро образа AltLinux) |
| `kernel-modules-usb-vhci-6.18` | то же для ядра 6.18 |
| `kernel-source-usb-vhci` | архив исходников в `/usr/src/kernel/sources` для сборки под своё ядро |

Модуль собран ровно под версию ядра, указанную в spec (`k612_ver`,
`k612_rel`, `k618_ver`, `k618_rel`), и требует `kernel-image-<flavour>`
этой версии, как все `kernel-modules-*` в ALT. `update-kernel` находит
модуль по Provides `kernel-modules-usb-vhci-<версия>-<flavour>-<релиз>`.

Пользователи модуля: библиотека `libusb_vhci` и эмулятор ключей HASP
`usbhasp-vhci` (репозиторий `usbhasp`, ветка `vhci_version`; основному
пакету `usbhasp` модуль не нужен). `usbhasp-vhci.service` сам загружает модули (`modprobe -a usb-vhci-hcd usb-vhci-iocifc`).

## Сборка и выкладка

```bash
cd ~/aflinux/git/RPM/usb-vhci
git checkout afalina
~/aflinux/git/RPM/build-gear.sh usb-vhci
```

rpm попадают в `~/aflinux/repo/x86_64/RPMS.aflinux`, src.rpm в
`~/aflinux/repo/srpm`, индексы пересобираются, ветки и теги уходят
на GitHub.

Установка на машине (от root):

```bash
apt-get update && apt-get install kernel-modules-usb-vhci-6.12
```

```bash
modprobe -a usb-vhci-hcd usb-vhci-iocifc && ls /dev/usb-vhci
```

## Обновление

### Новое ядро в p11 (главный случай)

После каждого обновления `kernel-image-6.12` или `kernel-image-6.18`
в p11 модули надо пересобрать, иначе пакет с модулем не встанет рядом
с новым ядром.

```bash
cd ~/aflinux/git/RPM/usb-vhci
./update-sources.sh          # сверить версии ядер в spec с p11
./update-sources.sh -c       # то же + gear-commit, тег, сборка и выкладка
```

Версии ядер скрипт берёт из rdb.altlinux.org (ветка p11), без сети из
`apt-cache policy` этой машины. Если они совпали со spec, ничего не
меняется. Иначе ставит новые версии в `%define`, Release
`alt2.afalina<N+1>`, запись в changelog.

Если новое ядро сломало сборку (упало в `%build`), правка в исходниках
`usb-vhci-hcd.c` / `usb-vhci-iocifc.c` с проверкой версии через
`LINUX_VERSION_CODE`, отдельным коммитом в `afalina`.

### Новый flavour ядра

Добавить в spec блок `%define kXXX_ver/kXXX_rel`, `kdirXXX`,
`BuildRequires: kernel-headers-modules-<flavour>`, подпакет
`kernel-modules-%name-<flavour>`, строку `make` в `%build`, `install`
в `%install`, `%files`; в `update-sources.sh` дописать flavour в цикл
`for f in 6.12 6.18`. Убранный из p11 flavour удаляется так же.

### Новая версия ALT

Если ALT когда-нибудь обновит gear (тег `<версия>-altN`):

```bash
git fetch origin --tags
git merge <тег ALT>
```

Конфликты в spec решать с сохранением наших подпакетов, затем Release
`<релиз ALT>.afalina1`, `add_changelog`, `gear-commit`, `gear-create-tag`.

## Проверка на живой машине

Модули собираются в hasher, но загрузить их там нельзя. После установки
на машину с ядром 6.12 проверить `modprobe`, наличие `/dev/usb-vhci` и
`systemctl start usbhasp-vhci` с ключом в `/etc/usbhaspkey/`.
