# Mirrors omacom/omarchy-pkgs pkgbuilds/qtengine (0.2.4-12).
# BuildRequires for Fedora's Qt and KF packages follow
# KernelFreeze/caelestia-shell-fedora's qtengine.spec (MIT).

# Split like the PKGBUILD (and Fedora's kvantum), so the Qt6 platform theme
# does not drag in Qt5 and KDE Frameworks 5. Both halves read the same
# config.json.
#
# The plugins use Qt's private QPA API, so each build only loads with the Qt
# minor version it was built against. RPM records that as a dependency on
# libQt6Gui.so.6(Qt_6.<minor>_PRIVATE_API), which holds back a Fedora Qt minor
# update until this recipe is rebuilt with a Fedora-only Release (.1, .2...),
# as Arch rebuilds it through rebuild_on.

Name:           qtengine
Version:        0.2.4
Release:        12%{?dist}
Summary:        Easily configurable Qt6 platform theme using KDE color schemes
License:        BSD-2-Clause
URL:            https://github.com/kossLAN/qtengine
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  extra-cmake-modules
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  kf6-kconfig-devel
BuildRequires:  kf6-kcolorscheme-devel
BuildRequires:  kf6-kiconthemes-devel
BuildRequires:  qt5-qtbase-devel
BuildRequires:  qt5-qtbase-private-devel
# Qt5ThemeSupport ships only as a static library.
BuildRequires:  qt5-qtbase-static
BuildRequires:  qt5-qtquickcontrols2-devel
BuildRequires:  kf5-kconfig-devel
BuildRequires:  kf5-kconfigwidgets-devel
BuildRequires:  kf5-kiconthemes-devel

%description
A Qt6 platform theme that reads a KDE color scheme, icon theme, widget style
and fonts from one JSON file. Enable it with QT_QPA_PLATFORMTHEME=qtengine.

%package        qt5
Summary:        Easily configurable Qt5 platform theme using KDE color schemes

%description    qt5
The Qt5 build of the qtengine platform theme. It reads the same config.json
as the Qt6 build.

%prep
%autosetup

%build
# QtQuick Controls support (the theme.quickStyle option) is optional upstream
# and silently dropped when the module is missing; require it. The common
# libraries land in %%{_libdir}, so no install RPATH is needed.
%define _vpath_builddir build-qt6
%cmake -G Ninja \
  -DCMAKE_SKIP_INSTALL_RPATH=ON \
  -DCMAKE_REQUIRE_FIND_PACKAGE_Qt6QuickControls2=ON \
  -DBUILD_QT5=OFF \
  -DQT6_PLUGINDIR=%{_qt6_plugindir}
%cmake_build

# Fedora's Qt5 loads plugins from %%{_qt5_plugindir}, not upstream's default
# lib/qt5/plugins.
%define _vpath_builddir build-qt5
%cmake -G Ninja \
  -DCMAKE_SKIP_INSTALL_RPATH=ON \
  -DCMAKE_REQUIRE_FIND_PACKAGE_Qt5QuickControls2=ON \
  -DBUILD_QT6=OFF \
  -DQT5_PLUGINDIR=%{_qt5_plugindir}
%cmake_build

%install
%define _vpath_builddir build-qt6
%cmake_install
%define _vpath_builddir build-qt5
%cmake_install

%files
%license LICENSE
%doc README.md
%{_libdir}/libqt6engine-common.so
%{_qt6_plugindir}/platformthemes/libqt6engine-plugin.so
%{_qt6_plugindir}/styles/libqt6engine-style.so

%files qt5
%license LICENSE
%{_libdir}/libqt5engine-common.so
%{_qt5_plugindir}/platformthemes/libqt5engine-plugin.so
%{_qt5_plugindir}/styles/libqt5engine-style.so

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.2.4-12
- Rebuild, following omarchy-pkgs 469d9e8d.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.2.4-10
- Package for Omadora, split into Qt6 and Qt5 builds like the PKGBUILD.
