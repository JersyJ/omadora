# Mirrors omacom/omarchy-pkgs pkgbuilds/claude-desktop (19.56994.1-1): Anthropic's
# own Debian package (the Linux beta ships only through it), repacked with
# Omarchy's launcher.

%global pkgs_commit 469d9e8d273ab8dace789a23ab22f246da4c5ec3
%global debug_package %{nil}
%global __strip /bin/true
%global __brp_check_rpaths %{nil}
%global _build_id_links none

Name:           claude-desktop
Version:        19.56994.1
Release:        1%{?dist}
Summary:        Official Claude desktop app with Claude Code
License:        LicenseRef-proprietary
URL:            https://claude.ai
Source0:        https://downloads.claude.ai/claude-desktop/apt/stable/pool/main/c/claude-desktop/claude-desktop_%{version}_amd64.deb
Source1:        https://raw.githubusercontent.com/omacom/omarchy-pkgs/%{pkgs_commit}/pkgbuilds/claude-desktop/claude-desktop-launcher.sh

ExclusiveArch:  x86_64
AutoReqProv:    no

BuildRequires:  bsdtar

Requires:       alsa-lib
Requires:       at-spi2-core
Requires:       bash
Requires:       glibc
Requires:       libgcc
Requires:       gtk3
Requires:       libdrm
Requires:       libnotify
Requires:       libsecret
Requires:       libxcb
Requires:       libXtst
Requires:       mesa-libgbm
Requires:       nss
Requires:       libuuid
Requires:       xdg-desktop-portal
Requires:       xdg-utils
Recommends:     gnome-keyring
# Claude Code sandboxing.
Recommends:     bubblewrap
Recommends:     socat
# Cowork runs tasks in a local virtual machine.
Suggests:       qemu-system-x86
Suggests:       edk2-ovmf
Suggests:       virtiofsd

%description
The official Claude desktop app, with Claude Code and Cowork. Anthropic's
Debian package, repacked with Omarchy's launcher, which starts it on Wayland
and reads extra flags from ~/.config/claude-desktop-flags.conf.

%prep
%setup -q -c -T -n %{name}-%{version}
bsdtar -xOf "%{SOURCE0}" data.tar.xz | bsdtar --no-same-owner -xf -

%build
# Nothing to build: Anthropic's release.

%install
cp -a usr %{buildroot}/
# Upstream's /usr/bin/claude-desktop is a bare link to the Electron binary;
# Omarchy's launcher picks the Wayland platform instead.
rm -f %{buildroot}%{_bindir}/claude-desktop
install -m 0755 "%{SOURCE1}" %{buildroot}%{_bindir}/claude-desktop
install -D -m 0644 usr/share/doc/claude-desktop/copyright %{buildroot}%{_licensedir}/%{name}/copyright
# Cowork probes /usr/share/OVMF/OVMF_CODE{_4M,}.fd (VARS beside it) and
# /usr/libexec/virtiofsd. Fedora's edk2-ovmf and virtiofsd ship those paths, so
# unlike Arch this package needs no links.
# Chromium's sandbox helper stays setuid root, as in Anthropic's package.
chmod 4755 %{buildroot}%{_prefix}/lib/claude-desktop/chrome-sandbox
# Debian package-policy files.
rm -rf %{buildroot}%{_docdir} %{buildroot}%{_datadir}/lintian

%files
%license %{_licensedir}/%{name}/copyright
%{_bindir}/claude-desktop
%{_prefix}/lib/claude-desktop
%{_datadir}/applications/com.anthropic.Claude.desktop
%{_datadir}/icons/hicolor/*/apps/*
%{_datadir}/pixmaps/claude-desktop.png

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 19.56994.1-1
- Update to 19.56994.1, following omarchy-pkgs 469d9e8d.

* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 18.19841.1-1
- Update to 18.19841.1-1, mirroring omarchy-pkgs.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 6.28899.6-1
- Update to 6.28899.6-1, mirroring omarchy-pkgs.
- Package the new pixmap icon; drop the /usr/share/edk2 links the app never probes.

* Tue Oct 13 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2.31226.1-1
- Package for Omadora, mirroring omarchy-pkgs.
