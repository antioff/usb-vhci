#!/bin/sh -eu
# Пересобрать модули usb-vhci под текущие ядра p11 (6.12 и 6.18).
#
# Модули ядра собираются под точную версию ядра, поэтому после каждого
# обновления kernel-image-6.12 или kernel-image-6.18 в p11 пакет нужно
# пересобрать. Сам драйвер (исходники) меняется редко: upstream мёртв
# с 2016 года, правки для новых ядер живут в ветке afalina.
#
# Что делает:
#  1) узнаёт текущие версии kernel-headers-modules-6.12/6.18 в p11
#     (API rdb.altlinux.org, при недоступности: apt-cache хоста);
#  2) если они совпадают с k612_ver/k612_rel и k618_ver/k618_rel в spec:
#     сообщает и ничего не меняет;
#  3) иначе ставит новые версии, Release alt2.afalina<N+1>, запись
#     в changelog;
#  4) с ключом -c: gear-commit, gear-create-tag и сборка с выкладкой
#     (../build-gear.sh usb-vhci).
#
# Запуск: ./update-sources.sh [-c]
COMMIT=0
[ "${1:-}" = "-c" ] && COMMIT=1

G="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
SPEC="$G/.gear/usb-vhci-vhci_hcd.spec"
cd "$G"
if [ "$COMMIT" = 1 ] && [ -n "$(git status --porcelain)" ]; then
	echo "uncommitted changes in $G, commit them first" >&2
	exit 1
fi

# kver FLAVOUR -> "версия релиз"
kver() {
	curl -fs "https://rdb.altlinux.org/api/package/package_info?name=kernel-headers-modules-$1&branch=p11&arch=x86_64" |
		python3 -c 'import json,sys; p=json.load(sys.stdin)["packages"][0]; print(p["version"], p["release"])' 2>/dev/null ||
		apt-cache policy "kernel-headers-modules-$1" |
		sed -n 's/^ *Кандидат: \([^-]*\)-\([^:]*\):.*/\1 \2/p; s/^ *Candidate: \([^-]*\)-\([^:]*\):.*/\1 \2/p'
}

changed=
for f in 6.12 6.18; do
	k="$(echo "$f" | tr -d .)"
	set -- $(kver "$f")
	[ $# = 2 ] || { echo "cannot find kernel-headers-modules-$f in p11" >&2; exit 1; }
	old="$(sed -n "s/^%define k${k}_ver //p" "$SPEC")-$(sed -n "s/^%define k${k}_rel //p" "$SPEC")"
	echo "kernel $f: p11 $1-$2, spec $old"
	if [ "$1-$2" != "$old" ]; then
		sed -i "s/^%define k${k}_ver .*/%define k${k}_ver $1/; s/^%define k${k}_rel .*/%define k${k}_rel $2/" "$SPEC"
		changed="$changed $f=$1-$2"
	fi
done
if [ -z "$changed" ]; then
	echo "already up to date"
	exit 0
fi

N="$(sed -n 's/^Release: .*\.afalina\([0-9]*\)$/\1/p' "$SPEC")"
sed -i "s/^\(Release: .*\.afalina\)[0-9]*$/\1$((N + 1))/" "$SPEC"
add_changelog -e "- rebuild for kernels$changed" "$SPEC"
echo "updated:$changed"

if [ "$COMMIT" = 1 ]; then
	git add -A
	gear-commit --no-edit
	gear-create-tag
	"$G/../build-gear.sh" usb-vhci
else
	echo "next: git add -A && gear-commit && gear-create-tag && ../build-gear.sh usb-vhci"
fi
