# Mirrors omacom/omarchy-pkgs pkgbuilds/omasnap (1.27.0-3).
# Based on kamm3r/omadora-pkg (MIT).

%global debug_package %{nil}

Name:           omasnap
Version:        1.27.0
Release:        3%{?dist}
Summary:        Wayland screenshot and annotation overlay for Hyprland
License:        MIT AND OFL-1.1 AND ISC
URL:            https://github.com/omacom/omasnap
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  pkgconf-pkg-config
BuildRequires:  qt6-qtbase-devel
BuildRequires:  layer-shell-qt-devel
BuildRequires:  libdeflate-devel
BuildRequires:  wayland-devel
BuildRequires:  wayland-protocols-devel
# The smoke suite runs the real OCR engine and draws with Noto Sans.
BuildRequires:  tesseract
BuildRequires:  tesseract-langpack-eng
BuildRequires:  google-noto-sans-fonts
# run-clang-tidy: with it, CMake registers the omasnap_lint test.
BuildRequires:  clang
BuildRequires:  clang-tools-extra
Requires:       hicolor-icon-theme
Requires:       hyprland
Requires:       layer-shell-qt
Requires:       tesseract
Requires:       tesseract-langpack-eng
Requires:       wl-clipboard
# xdg-open and xdg-mime for Show in folder.
Requires:       xdg-utils

%description
Omasnap captures and annotates screenshots on the Hyprland desktop.

%prep
%autosetup

%build
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=%{_prefix} -DOMASNAP_VERSION=%{version}
cmake --build build --parallel 4

%install
DESTDIR=%{buildroot} cmake --install build

%check
# The suite fsyncs its documents under /tmp and has 5-second settle windows,
# so flush the build's dirty pages first (as upstream's check() does).
runtime_dir=$(mktemp -d /dev/shm/omasnap-runtime.XXXXXX)
trap 'rm -rf "$runtime_dir"' EXIT
sync
XDG_RUNTIME_DIR="$runtime_dir" QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME= QT_STYLE_OVERRIDE= QT_FORCE_STDERR_LOGGING=1 ctest --test-dir build --output-on-failure --no-tests=error

%files
%license LICENSE
%doc README.md
%{_bindir}/omasnap
%{_datadir}/applications/omasnap.desktop
%{_datadir}/icons/hicolor/scalable/apps/omasnap.svg
%{_datadir}/licenses/omasnap/*.txt

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.27.0-3
- Rebuild, following omarchy-pkgs 469d9e8d.

* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.27.0-1
- Update to the release pinned in omarchy-pkgs 8c263bce.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.26.3-3
- Update to the release pinned in omarchy-pkgs 78b5ca75: link libdeflate,
  install the icon, require xdg-utils, and run the clang-tidy test.

* Mon Oct 12 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.21.0-2
- Package for Omadora, based on kamm3r/omadora-pkg.

* Mon Sep 28 2026 kamm3r - 1.21.0-3
- Install the OCR engine, English model, and test font in the buildroot.

* Mon Sep 28 2026 kamm3r - 1.21.0-2
- Provide an XDG runtime directory for the smoke test in clean builds.

* Mon Sep 28 2026 kamm3r - 1.21.0-1
- Port the upstream Omarchy screenshot overlay to Fedora.
