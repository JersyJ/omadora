# Mirrors omacom/omarchy-pkgs pkgbuilds/plain (0.4.3-1).
# plain.install only refreshes the desktop and icon caches; Fedora's file
# triggers do that, so the spec has no scriptlets.

%global debug_package %{nil}

Name:           plain
Version:        0.4.3
Release:        1%{?dist}
Summary:        Omarchy's text editor for config files
License:        MIT
URL:            https://github.com/omacom/plain
# CMakeLists.txt reads the version from the plain-<version> directory name,
# which %%autosetup keeps.
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
Requires:       qt6-qtbase
Requires:       qt6-qtdeclarative
Requires:       qt6-qtwayland
Requires:       xdg-desktop-portal
Requires:       hicolor-icon-theme

%description
Plain is Omarchy's text editor for config files. It follows Omarchy's theme,
font and language, highlights Lua, hyprlang/INI, TOML, JSON, YAML, shell and
CSS, and keeps to one window and one file.

%prep
%autosetup

%build
./bin/build

%install
install -D -m 0755 build/plain %{buildroot}%{_bindir}/plain
install -D -m 0644 pkgbuild/plain.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/plain.svg
install -D -m 0644 pkgbuild/plain.desktop %{buildroot}%{_datadir}/applications/plain.desktop

%files
%license LICENSE
%doc README.md
%{_bindir}/plain
%{_datadir}/icons/hicolor/scalable/apps/plain.svg
%{_datadir}/applications/plain.desktop

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.4.3-1
- Update to 0.4.3, following omarchy-pkgs 469d9e8d.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.4.2-1
- Package Omarchy's config file editor, now in Omarchy's base package set.
