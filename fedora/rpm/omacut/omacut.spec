# Mirrors omacom/omarchy-pkgs pkgbuilds/omacut (0.8.4-1).
# Based on kamm3r/omadora-pkg (MIT).

%global debug_package %{nil}

Name:           omacut
Version:        0.8.4
Release:        1%{?dist}
Summary:        Simple Qt video trimmer using FFmpeg
License:        MIT
URL:            https://github.com/omacom/omacut
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtmultimedia-devel
Requires:       ffmpeg
Requires:       qt6-qtdeclarative
Requires:       qt6-qtmultimedia
Requires:       qt6-qtwayland
Requires:       xdg-desktop-portal
Requires:       hicolor-icon-theme

%description
Omacut trims video clips with a small Qt Quick interface and FFmpeg.

%prep
%autosetup

%build
# bin/build's CMake steps, but only the app target: the test binary builds a
# QDragEnterEvent from a QPointF, and Fedora 45's Qt 6.11 takes only a QPoint.
# Upstream's PKGBUILD runs no tests (its checkdepends has no check()).
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target omacut -j%{?_smp_build_ncpus}

%install
install -D -m 0755 build/omacut %{buildroot}%{_bindir}/omacut
install -D -m 0644 pkgbuild/omacut.desktop %{buildroot}%{_datadir}/applications/omacut.desktop
install -D -m 0644 pkgbuild/omacut.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/omacut.svg

%files
%license LICENSE
%{_bindir}/omacut
%{_datadir}/applications/omacut.desktop
%{_datadir}/icons/hicolor/scalable/apps/omacut.svg

%changelog
* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.8.4-1
- Update to the release pinned in omarchy-pkgs 78b5ca75: the repository moved
  to omacom/omacut, build with CMake, and require qt6-qtwayland.

* Mon Oct 12 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.4.0-1
- Package for Omadora, based on kamm3r/omadora-pkg.

* Mon Sep 28 2026 kamm3r - 0.4.0-1
- Port the upstream Omarchy video trimmer to Fedora.
