# Mirrors omacom/omarchy-pkgs pkgbuilds/omawrite (0.7.9-1).
# Based on kamm3r/omadora-pkg (MIT).

%global debug_package %{nil}

Name:           omawrite
Version:        0.7.9
Release:        1%{?dist}
Summary:        Simple Markdown writing app built with Qt Quick
License:        MIT AND OFL-1.1
URL:            https://github.com/omacom/omawrite
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
# The test target links Qt6::GuiPrivate.
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
Requires:       qt6-qtdeclarative
Requires:       qt6-qtwayland
Requires:       xdg-desktop-portal
Requires:       hicolor-icon-theme

%description
Omawrite is a focused Markdown editor with Omarchy theme integration.

%prep
%autosetup

%build
# bin/build is CMake now. Upstream's PKGBUILD runs no tests, so neither do we.
./bin/build

%install
install -D -m 0755 build/omawrite %{buildroot}%{_bindir}/omawrite
install -D -m 0644 pkgbuild/omawrite.desktop %{buildroot}%{_datadir}/applications/omawrite.desktop
install -D -m 0644 pkgbuild/omawrite.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/omawrite.svg

%files
%license LICENSE
%license fonts/OFL.txt
%{_bindir}/omawrite
%{_datadir}/applications/omawrite.desktop
%{_datadir}/icons/hicolor/scalable/apps/omawrite.svg

%changelog
* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.7.9-1
- Update to the release pinned in omarchy-pkgs 8c263bce.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.7.8-1
- Update to the release pinned in omarchy-pkgs 78b5ca75: build with CMake
  and require qt6-qtwayland.

* Mon Oct 12 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.6.0-2
- Package for Omadora, based on kamm3r/omadora-pkg.

* Tue Oct 06 2026 kamm3r - 0.6.0-1
- Update to the release pinned on upstream master.

* Mon Sep 28 2026 kamm3r - 0.5.0-1
- Port the upstream Omarchy Markdown editor to Fedora.
