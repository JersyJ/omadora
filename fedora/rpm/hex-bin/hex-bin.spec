# Mirrors omacom/omarchy-pkgs pkgbuilds/hex-bin (3.9.1-1): Anomaly's release
# binary, the same file by the same checksum. Anomaly has an RPM too, but no
# repository to update it from.

%global pkgs_commit 469d9e8d273ab8dace789a23ab22f246da4c5ec3
%global debug_package %{nil}
%global __strip /bin/true
%global __brp_check_rpaths %{nil}
%global _build_id_links none
# Anomaly's release files live under their own SHA-256.
%global hex_x64 c954afdfa9cc596fe56c4b8cd4f7c48a72544ff62c453c1ab85669a2d8a5889e

Name:           hex-bin
Version:        3.9.1
Release:        1%{?dist}
Summary:        Hex voice dictation: hold a key, speak, and it types (not the hex dump tool)
License:        MIT
URL:            https://github.com/anomalyco/hex
Source0:        https://anoma.ly/release/hex/files/%{hex_x64}/hex#/hex-%{version}-linux-x64
Source1:        https://raw.githubusercontent.com/omacom/omarchy-pkgs/%{pkgs_commit}/pkgbuilds/hex-bin/hex.desktop
Source2:        https://raw.githubusercontent.com/omacom/omarchy-pkgs/%{pkgs_commit}/pkgbuilds/hex-bin/hex.service
Source3:        https://raw.githubusercontent.com/omacom/omarchy-pkgs/%{pkgs_commit}/pkgbuilds/hex-bin/LICENSE

ExclusiveArch:  x86_64
BuildRequires:  systemd-rpm-macros

# RPM finds the linked libraries. These it loads at runtime.
Requires:       curl
Requires:       libX11
Requires:       libxcb
Requires:       libXcursor
Requires:       libXi
Requires:       libxkbcommon-x11
Requires:       libwayland-client
Requires:       openblas
# Hex records through ALSA; on PipeWire that needs the ALSA plugin.
Requires:       pipewire-alsa
Recommends:     wl-clipboard
Recommends:     wtype
Recommends:     mesa-vulkan-drivers
Recommends:     xdg-utils

%description
Hex is local voice dictation by Anomaly: hold a key, speak, and the text is
typed at the cursor. The first run downloads a speech model.

%prep
%setup -q -c -T
cp -p "%{SOURCE3}" LICENSE

%build
# Nothing to build: Anomaly's release binary.

%install
install -D -m 0755 "%{SOURCE0}" %{buildroot}%{_bindir}/hex
install -D -m 0644 "%{SOURCE1}" %{buildroot}%{_datadir}/applications/hex.desktop
install -D -m 0644 "%{SOURCE2}" %{buildroot}%{_userunitdir}/hex.service

%files
%license LICENSE
%{_bindir}/hex
%{_datadir}/applications/hex.desktop
%{_userunitdir}/hex.service

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 3.9.1-1
- Package for Omadora, mirroring omarchy-pkgs.
