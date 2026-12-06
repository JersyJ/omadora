# Mirrors omacom/omarchy-pkgs pkgbuilds/flowtunes (0.4.1-1).
# flowtunes.install only refreshes the desktop and icon caches, which
# Fedora's file triggers do, so the recipe needs no file from omarchy-pkgs.

%global debug_package %{nil}

Name:           flowtunes
Version:        0.4.1
Release:        1%{?dist}
Summary:        Endless music in the genre you pick, made with Omarchy local music models
License:        MIT
URL:            https://github.com/omacom/flowtunes
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtshadertools-devel
# %%check loads the real Main.qml (QtMultimedia, SVG icons) and makes its
# test MP3s with the ffmpeg CLI; noto-fonts is the PKGBUILD's checkdepends.
BuildRequires:  ffmpeg
BuildRequires:  qt6-qtmultimedia
BuildRequires:  qt6-qtsvg
BuildRequires:  google-noto-sans-fonts
Requires:       ffmpeg
Requires:       qt6-qtdeclarative
Requires:       qt6-qtmultimedia
Requires:       qt6-qtsvg
Requires:       qt6-qtwayland
Requires:       hicolor-icon-theme
# Arch optdepends: offered, not installed. It is in the base set anyway, and
# Flowtunes offers to set the model up when it is missing.
Suggests:       omarchy-local-ai

%description
Flowtunes plays endless music in the genre you pick. The tunes are made on
this machine by a local music model that omarchy-local-ai runs.

%prep
%autosetup

%build
./bin/build

%install
DESTDIR=%{buildroot} cmake --install build --prefix %{_prefix}
# %%license installs the same file.
rm -rf %{buildroot}%{_datadir}/licenses/%{name}

%check
QT_QPA_PLATFORM=offscreen ctest --test-dir build --output-on-failure

%files
%license LICENSE
%doc README.md
%{_bindir}/flowtunes
%{_datadir}/applications/flowtunes.desktop
%{_datadir}/icons/hicolor/scalable/apps/flowtunes.svg

%changelog
* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.4.1-1
- Update to the release pinned in omarchy-pkgs 8c263bce.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.4.0-1
- Package Flowtunes for Omadora, from the omarchy-pkgs recipe.
