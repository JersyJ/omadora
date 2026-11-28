# Mirrors omacom/omarchy-pkgs pkgbuilds/omacalc (0.4.2-1).
# Based on kamm3r/omadora-pkg (MIT).

%global debug_package %{nil}

Name:           omacalc
Version:        0.4.2
Release:        1%{?dist}
Summary:        Simple calculator built with Qt Quick
License:        MIT AND OFL-1.1
URL:            https://github.com/omacom-io/omacalc
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
Requires:       qt6-qtdeclarative
Requires:       qt6-qtwayland
Requires:       hicolor-icon-theme
Requires:       xdg-desktop-portal

%description
A small desktop calculator with a Qt Quick interface.

%prep
%autosetup

%build
# bin/build is CMake now. It also builds the test binary, which upstream's
# PKGBUILD does not run.
./bin/build

%install
install -D -m 0755 build/omacalc %{buildroot}%{_bindir}/omacalc
install -D -m 0644 pkgbuild/omacalc.desktop %{buildroot}%{_datadir}/applications/omacalc.desktop
install -D -m 0644 pkgbuild/omacalc.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/omacalc.svg

%files
%license LICENSE
%license fonts/OFL.txt
%{_bindir}/omacalc
%{_datadir}/applications/omacalc.desktop
%{_datadir}/icons/hicolor/scalable/apps/omacalc.svg

%changelog
* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.4.2-1
- Update to the release pinned in omarchy-pkgs 78b5ca75: build with CMake,
  take the desktop file and icon from the release tarball, and require
  qt6-qtwayland.

* Mon Oct 12 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.2.2-1
- Package for Omadora, based on kamm3r/omadora-pkg.

* Mon Sep 28 2026 kamm3r - 0.2.2-1
- Port the upstream Omarchy calculator recipe to Fedora.
