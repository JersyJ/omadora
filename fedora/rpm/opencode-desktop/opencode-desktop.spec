# OpenCode's own release RPM, repacked: it is unsigned and sets up no repository,
# so an install from its URL would never update. Named as Arch's package, which
# Omarchy's menu installs; omarchy-pkgs has no recipe for it.

%global debug_package %{nil}
%global __strip /bin/true
%global __brp_check_rpaths %{nil}
%global _build_id_links none

Name:           opencode-desktop
Version:        2.6.7
Release:        1%{?dist}
Summary:        OpenCode's desktop app, an open source coding agent
License:        MIT
URL:            https://github.com/anomalyco/opencode
Source0:        %{url}/releases/download/v%{version}/opencode-desktop-linux-x86_64.rpm#/opencode-desktop-%{version}-x86_64.rpm

ExclusiveArch:  x86_64
BuildRequires:  cpio
Provides:       opencode = %{version}-%{release}
Conflicts:      opencode

%description
The desktop app of OpenCode, an open source AI coding agent.

%prep
%setup -q -c -T
rpm2cpio "%{SOURCE0}" | cpio -idm --quiet

%build
# Nothing to build: OpenCode's release.

%install
cp -a opt usr %{buildroot}/
rm -rf %{buildroot}%{_prefix}/lib/.build-id
# Ubuntu's AppArmor profile; Fedora runs SELinux.
rm -f %{buildroot}%{_datadir}/opencode/apparmor-profile

%files
%license usr/share/doc/opencode/LICENSE
%{_docdir}/opencode
%{_bindir}/opencode
/opt/OpenCode
%{_datadir}/opencode
%{_datadir}/applications/ai.opencode.desktop.desktop
%{_datadir}/applications/opencode-desktop.desktop
%{_datadir}/icons/hicolor/*/apps/*

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2.6.7-1
- Package for Omadora.
