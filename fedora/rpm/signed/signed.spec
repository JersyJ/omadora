# Mirrors omacom/omarchy-pkgs pkgbuilds/signed (0.3.2-8).
# Based on whelanh/omarchy-fedora (MIT).

%global debug_package %{nil}

Name:           signed
Version:        0.3.2
Release:        8%{?dist}
Summary:        Sign PDFs and fill them in with text and dates

License:        MIT
URL:            https://github.com/omacom/signed
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  pkgconfig(poppler-qt6)
BuildRequires:  pkgconfig(libqpdf)

Requires:       qt6-qtbase
Requires:       qt6-qtdeclarative
Requires:       qt6-qtwayland
Requires:       poppler-qt6
Requires:       qpdf
# The digital seal makes and imports its certificates with certutil and
# pk12util (Arch's nss carries them; Fedora splits them into nss-tools).
Requires:       nss-tools
Requires:       xdg-desktop-portal
Requires:       hicolor-icon-theme
Requires:       google-noto-sans-fonts

%description
Signed signs PDFs and fills them in with text and dates. It is a native Omarchy
Qt6 application that opens documents through the XDG desktop portal and writes
the stamped result with qpdf.

%prep
%autosetup

%build
# bin/build is CMake now. It also builds the test binary, which upstream's
# PKGBUILD does not run (its checkdepends has no check() to use it).
./bin/build

%install
install -Dm755 build/signed %{buildroot}%{_bindir}/signed
install -Dm644 pkgbuild/signed.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/signed.svg
install -Dm644 pkgbuild/signed.desktop %{buildroot}%{_datadir}/applications/signed.desktop
install -Dm644 README.md %{buildroot}%{_datadir}/doc/%{name}/README.md

%files
%license LICENSE
%doc %{_datadir}/doc/%{name}/README.md
%{_bindir}/signed
%{_datadir}/icons/hicolor/scalable/apps/signed.svg
%{_datadir}/applications/signed.desktop

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.3.2-8
- Rebuild, following omarchy-pkgs 469d9e8d.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.3.2-4
- Update to 0.3.2-4: built with CMake, needs nss-tools for the digital seal.

* Mon Oct 12 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.1.0-1
- Package for Omadora, based on whelanh/omarchy-fedora.

* Sun Oct 11 2026 whelanh <brickhousedevelopers@gmail.com> - 0.1.0-1
- Initial Fedora package: Omarchy PDF signing app (v0.1.0)
