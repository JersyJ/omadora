# Mirrors omacom/omarchy-pkgs pkgbuilds/fantasi (0.3.4-1).
#
# One Fedora patch: a first-run test reads the fake engine's log as soon as
# the file exists, which on COPR's busy builders is before the line it checks
# is written. It belongs upstream; drop it once omacom/fantasi takes it.

%global debug_package %{nil}

Name:           fantasi
Version:        0.3.4
Release:        1%{?dist}
Summary:        Make and change images with Omarchy local image models
License:        MIT
URL:            https://github.com/omacom/fantasi
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
Patch0:         fantasi-first-run-test-race.patch
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtshadertools-devel
# %%check loads the real Main.qml: it imports QtMultimedia and draws SVG icons.
# Arch's chroot gets these from depends; rpmbuild does not.
BuildRequires:  qt6-qtmultimedia
BuildRequires:  qt6-qtsvg
BuildRequires:  google-noto-sans-fonts
# Nothing links QtMultimedia, QtSvg or QtWayland, so the automatic library
# dependencies miss them. Fedora's qt6-qtmultimedia carries the FFmpeg media
# plugin that Arch splits into qt6-multimedia-ffmpeg. The ffmpeg command
# makes video thumbnails and song waveforms.
Requires:       ffmpeg
Requires:       hicolor-icon-theme
Requires:       qt6-qtdeclarative
Requires:       qt6-qtmultimedia
Requires:       qt6-qtsvg
Requires:       qt6-qtwayland
Requires:       xdg-desktop-portal
# Arch's optdepend omarchy-local-ai (which runs the models behind
# omarchy-models) is not added: it has no Fedora package yet.

%description
Fantasi makes images, video clips and songs on your own machine with the local
AI models of Omarchy. It also sets up, starts, stops and removes these models.

%prep
%autosetup -p1

%build
./bin/build

%check
runtime_dir=$(mktemp -d /dev/shm/fantasi-runtime.XXXXXX)
trap 'rm -rf "$runtime_dir"' EXIT
XDG_RUNTIME_DIR="$runtime_dir" QT_QPA_PLATFORM=offscreen ctest --test-dir build --output-on-failure --no-tests=error

%install
DESTDIR=%{buildroot} cmake --install build --prefix %{_prefix}

%files
%license %{_datadir}/licenses/%{name}/LICENSE
%doc README.md
%{_bindir}/fantasi
%{_datadir}/applications/fantasi.desktop
%{_datadir}/icons/hicolor/scalable/apps/fantasi.svg

%changelog
* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.3.4-1
- Update to the release pinned in omarchy-pkgs 8c263bce. Re-make the
  first-run test patch, which 0.3.4 still needs.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.3.0-1
- Package Fantasi for Omadora, mirroring the omarchy-pkgs PKGBUILD.
- Wait for the download line in the first-run test, which raced on COPR.
