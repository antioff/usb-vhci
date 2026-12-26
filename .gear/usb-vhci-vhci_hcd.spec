# usb-vhci (AltLinux fork of the ALT gear repo usb-vhci): USB Virtual Host
# Controller kernel driver, kernel source package plus ready-built modules
# for the p11 kernel flavours 6.12 and 6.18.
#
# NOTE (ASCII header): rpmbuild in ALT checks the beginning of a spec file
# and refuses it ("does not appear to be a specfile") when it contains
# non-ASCII bytes. This English header is therefore kept longer than 1 KiB
# and all detailed comments in Russian follow below it. Do not shorten it
# and do not put Russian text above the line of dashes.
#
# Why a fork: ALT has usb-vhci only up to p10 (last built 2020), p11 has
# neither kernel-source-usb-vhci nor kernel-modules-usb-vhci-*. The driver
# did not compile on 6.x kernels; the afalina branch carries the fixes in
# the source tree (struct class without owner since 6.4, void remove of
# platform_driver since 6.11, put_user on an array member).
#
# Kernel versions: the exact kernel-headers-modules versions the modules
# are built against are pinned below (k612_ver, k618_ver and releases);
# ./update-sources.sh reads the current ones from apt (p11), updates them
# and bumps Release, so every kernel update in p11 gives a rebuild.
#
# Maintainer notes and update procedure: README-AFALINA.md.
# -------------------------------------------------------------------------
# Форк gear ALT usb-vhci для AltLinux: исходники модуля (kernel-source) и
# готовые модули для ядер p11 6.12 (ядро образа AltLinux) и 6.18.
# Модули нужны эмулятору ключей HASP usbhasp (через libusb_vhci).
#
# Версии ядер ниже ставит ./update-sources.sh по apt p11. Модуль
# собирается ровно под эту версию ядра и требует её (kernel-image-<flavour>
# той же версии), как пакеты kernel-modules-* в ALT; update-kernel находит
# модуль по Provides kernel-modules-usb-vhci-<версия>-<flavour>-<релиз>.
# В комментариях spec не пишем знак процента: rpm раскрывает макросы и в них.

# ядро 6.12 (ядро образа AltLinux на p11)
%define k612_ver 6.12.121
%define k612_rel alt1
# ядро 6.18
%define k618_ver 6.18.67
%define k618_rel alt1

%define kdir612 /lib/modules/%k612_ver-6.12-%k612_rel
%define kdir618 /lib/modules/%k618_ver-6.18-%k618_rel

Name: usb-vhci
Version: 1.15
Release: alt2.afalina2

Summary: USB Virtual Host Controller Driver (VHCI)
License: GPLv2
Group: System/Kernel and hardware
ExclusiveArch: x86_64

Url: https://sourceforge.net/p/usb-vhci/vhci_hcd/ci/master/tree/
Source0: %name-%version.tar

BuildRequires(pre): rpm-build-kernel
BuildRequires: kernel-headers-modules-6.12 = %k612_ver-%k612_rel
BuildRequires: kernel-headers-modules-6.18 = %k618_ver-%k618_rel

%description
USB Virtual Host Controller Driver (VHCI)

%package -n kernel-source-%name
Summary: USB Virtual Host Controller Driver (VHCI) source.
Group: Development/Kernel
BuildArch: noarch

%description -n kernel-source-%name
USB Virtual Host Controller Driver (VHCI) source.

%package -n kernel-modules-%name-6.12
Summary: USB Virtual Host Controller Driver (VHCI) for kernel-image-6.12
Group: System/Kernel and hardware
Requires(pre,postun): kernel-image-6.12 = %k612_ver-%k612_rel
Provides: kernel-modules-%name-%k612_ver-6.12-%k612_rel = %EVR

%description -n kernel-modules-%name-6.12
USB Virtual Host Controller Driver (VHCI) modules usb-vhci-hcd and
usb-vhci-iocifc for kernel-image-6.12 %k612_ver-%k612_rel.

%package -n kernel-modules-%name-6.18
Summary: USB Virtual Host Controller Driver (VHCI) for kernel-image-6.18
Group: System/Kernel and hardware
Requires(pre,postun): kernel-image-6.18 = %k618_ver-%k618_rel
Provides: kernel-modules-%name-%k618_ver-6.18-%k618_rel = %EVR

%description -n kernel-modules-%name-6.18
USB Virtual Host Controller Driver (VHCI) modules usb-vhci-hcd and
usb-vhci-iocifc for kernel-image-6.18 %k618_ver-%k618_rel.

%prep
%setup -q
# в Makefile старый способ SUBDIRS=, ядра 5.4+ понимают только M=
sed -i s/SUBDIRS=/M=/g Makefile test/Makefile

%build
# по копии дерева на каждое ядро, чтобы объектные файлы не смешались
for f in 6.12 6.18; do
	rm -rf ../build-$f; cp -a . ../build-$f
done
make -C ../build-6.12 KDIR=%kdir612/build
make -C ../build-6.18 KDIR=%kdir618/build

%install
install -pDm0644 %_sourcedir/%name-%version.tar %kernel_srcdir/kernel-source-%name-%version.tar
install -d %buildroot%kdir612/misc %buildroot%kdir618/misc
install -pm0644 ../build-6.12/usb-vhci-hcd.ko ../build-6.12/usb-vhci-iocifc.ko %buildroot%kdir612/misc/
install -pm0644 ../build-6.18/usb-vhci-hcd.ko ../build-6.18/usb-vhci-iocifc.ko %buildroot%kdir618/misc/

%files -n kernel-source-%name
%attr(0644,root,root) %kernel_src/kernel-source-%name-%version.tar

%files -n kernel-modules-%name-6.12
%doc README COPYING
%kdir612/misc/usb-vhci-hcd.ko
%kdir612/misc/usb-vhci-iocifc.ko

%files -n kernel-modules-%name-6.18
%doc README COPYING
%kdir618/misc/usb-vhci-hcd.ko
%kdir618/misc/usb-vhci-iocifc.ko

%changelog
* Sun Dec 27 2026 antioff <nobody@altlinux.org> 1.15-alt2.afalina2
- rebuild for kernels 6.12=6.12.121-alt1 6.18=6.18.67-alt1

* Fri Dec 18 2026 antioff <nobody@altlinux.org> 1.15-alt2.afalina1
- Fixed build on 6.4+ and 6.11+ kernels.
- Build ready modules kernel-modules-usb-vhci-6.12 (6.12.120-alt1)
  and kernel-modules-usb-vhci-6.18 (6.18.66-alt1) for p11.

* Sat May 23 2020 Andrew A. Vasilyev <andy@altlinux.org> 1.15-alt2
- Fix 5.x kernels build.

* Fri Oct 18 2019 Andrew A. Vasilyev <andy@altlinux.org> 1.15-alt1
- Initial import for ALT.
