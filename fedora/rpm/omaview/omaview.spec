# Mirrors omacom/omarchy-pkgs pkgbuilds/omaview (0.1.2-1).

%global debug_package %{nil}

Name:           omaview
Version:        0.1.2
Release:        1%{?dist}
Summary:        Omarchy's picture viewer and media player
License:        MIT
URL:            https://github.com/omacom/omaview
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
# Only for qpa/qplatformnativeinterface.h (the window's wl_surface). Upstream
# calls it virtually and links no private symbols, so the package is not
# pinned to one Qt build the way Fedora pins real private-API users.
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtmultimedia-devel
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  /usr/bin/wayland-scanner

# The QML is compiled into the binary, so no qml() dependencies are generated.
Requires:       qt6-qtdeclarative
# Fedora's qt6-qtmultimedia ships the FFmpeg backend that Arch splits into
# qt6-multimedia-ffmpeg.
Requires:       qt6-qtmultimedia
Requires:       qt6-qtimageformats
Requires:       qt6-qtsvg
Requires:       qt6-qtwayland
# ffprobe and ffmpeg read chapters, tracks, subtitles and exact frames.
Requires:       ffmpeg
Requires:       wl-clipboard
Requires:       xdg-desktop-portal
Requires:       hicolor-icon-theme
# Arch optdepends: offered, not installed.
Suggests:       kf6-kimageformats
Suggests:       cups-client
Suggests:       wireplumber

%description
Omaview is Omarchy's picture viewer and media player: photos, videos and
music in one window, with a folder grid, a timeline with preview frames,
subtitles and Omarchy theme integration.

%prep
%autosetup

%build
./bin/build

%install
install -D -m 0755 build/omaview %{buildroot}%{_bindir}/omaview
install -D -m 0644 share/omaview.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/omaview.svg
install -D -m 0644 share/omaview.desktop %{buildroot}%{_datadir}/applications/omaview.desktop

%files
%license LICENSE
%doc README.md
%{_bindir}/omaview
%{_datadir}/applications/omaview.desktop
%{_datadir}/icons/hicolor/scalable/apps/omaview.svg

%changelog
* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.1.2-1
- Package Omarchy's media viewer for Omadora.
