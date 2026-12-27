# Mirrors omacom/omarchy-pkgs pkgbuilds/folio (0.8.7-1).
# The package name follows whelanh/omarchy-fedora (MIT): Fedora ships an
# unrelated folio (Toolstack's Markdown notes app, 26.x), which would win
# dnf's version comparison against Folio's 0.x and own /usr/share/doc/folio. The
# files keep upstream's names: Omarchy runs `folio` and its MIME defaults name
# folio.desktop. The PKGBUILD uses no other file from omarchy-pkgs.

%global debug_package %{nil}

Name:           omarchy-folio
Version:        0.8.7
Release:        1%{?dist}
Summary:        Files: Omarchy's file manager, quiet, keyboard-first and following the theme
License:        MIT
URL:            https://github.com/omacom/folio
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/folio-%{version}.tar.gz
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  pkgconf-pkg-config
BuildRequires:  fontconfig-devel
BuildRequires:  glib2-devel
BuildRequires:  zlib-devel
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
# Transient parents for portal dialogs (xdg-foreign-v2) use Qt's private QPA
# API and wayland-client; CMake leaves them out without both. RPM records the
# Qt minor version it was built against (Qt_6.<minor>_PRIVATE_API).
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  pkgconfig(wayland-client)
# Archive previews run bsdtar, which Arch's libarchive includes and Fedora
# packages on its own.
Requires:       bsdtar
Requires:       glib2
Requires:       hicolor-icon-theme
Requires:       qt6-qtbase
Requires:       qt6-qtdeclarative
Requires:       qt6-qtimageformats
Requires:       qt6-qtmultimedia
Requires:       qt6-qtsvg
Requires:       qt6-qtwayland
Requires:       xdg-utils
# Both own /usr/share/dbus-1/services/org.freedesktop.FileManager1.service.
# On Arch the file conflict keeps them apart (upstream migration 1794330979
# keeps Nautilus, without Files, where something still needs it); declared
# here, dnf reports it while resolving instead of failing the transaction.
Conflicts:      nautilus
# Arch optdepends: offered, not installed. Fedora splits Qt PDF out of
# qt6-webengine, pdftoppm is in poppler-utils, and glycin's thumbnailer is
# its own package. LocalSend is a Flatpak here (packages/map.tsv), and
# dropbox-cli is Dropbox's nautilus-dropbox from an on-demand repository.
Suggests:       qt6-qtpdf
Suggests:       ffmpegthumbnailer
Suggests:       papers
Suggests:       poppler-utils
Suggests:       glycin-thumbnailer
Suggests:       gvfs
Suggests:       tailscale
Suggests:       jq
Suggests:       xdg-terminal-exec

%description
Folio, shown as Files, is Omarchy's file manager: quiet, keyboard-first and
following the Omarchy theme and language. It also serves other apps' Open and
Save dialogs as an xdg-desktop-portal FileChooser backend, answers
org.freedesktop.FileManager1, and runs plugins for Tailscale, Dropbox and
LocalSend.

%prep
%autosetup -n folio-%{version}

%build
# bin/build's configure, without the tests: they use Qt 6.12's QPointF drag
# events, which Fedora's Qt 6.11 lacks, and the PKGBUILD runs no check().
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build -j%{_smp_build_ncpus}

%install
# Folio's own install rules: the binary, desktop files, portal, D-Bus
# services, icon and plugins, their commands still executable.
DESTDIR=%{buildroot} cmake --install build
# %%license and %%doc install these under this package's name, away from
# Fedora's folio, which owns /usr/share/doc/folio/README.md.
rm -rf %{buildroot}%{_datadir}/licenses/folio %{buildroot}%{_docdir}/folio

%files
%license LICENSE
%doc README.md docs/plugins.md
%{_bindir}/folio
%{_datadir}/applications/folio.desktop
%{_datadir}/applications/folio-chooser.desktop
%{_datadir}/dbus-1/services/org.omarchy.folio.FileManager1.service
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.desktop.folio.service
%{_datadir}/folio
%{_datadir}/icons/hicolor/scalable/apps/folio.svg
%{_datadir}/xdg-desktop-portal/portals/folio.portal

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.8.7-1
- Update to 0.8.7, following omarchy-pkgs 469d9e8d.

* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.8.4-1
- Update to the release pinned in omarchy-pkgs 8c263bce. Build with Qt's
  private Gui module and wayland-client, which turn on xdg-foreign parents.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.7.5-2
- Package Folio for Omadora as omarchy-folio, from the omarchy-pkgs recipe.
