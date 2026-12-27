# Mirrors omacom/omarchy-pkgs pkgbuilds/omarchy-themes-intros (2026.12.23.1-1).

Name:           omarchy-themes-intros
Version:        2026.12.23.1
Release:        1%{?dist}
Summary:        Background intro videos for the Omarchy themes
License:        MIT
URL:            https://github.com/omacom/omarchy-themes-intros
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildArch:      noarch

%description
The short intro videos that play before the built-in Omarchy themes'
background stills. Each <theme>/<name>.mp4 is installed to
/usr/share/omarchy/themes/<theme>/backgrounds/intros/<name>.mp4, next to the
still of the same name from omarchy-themes-backgrounds.

%prep
%autosetup

%build

%install
# dirname, not the PKGBUILD's ${intro%%/*}: rpm would halve the %%.
for intro in */*.mp4; do
  theme=$(dirname "$intro")
  install -D -m 0644 "$intro" "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds/intros/${intro#*/}"
done

%files
%license LICENSE
%doc README.md
# Like the PKGBUILD this does not depend on omarchy or
# omarchy-themes-backgrounds, so it co-owns the theme directories it fills.
%dir %{_datadir}/omarchy
%dir %{_datadir}/omarchy/themes
%dir %{_datadir}/omarchy/themes/*
%dir %{_datadir}/omarchy/themes/*/backgrounds
%{_datadir}/omarchy/themes/*/backgrounds/intros

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.12.23.1-1
- Update to 2026.12.23.1, following omarchy-pkgs 469d9e8d.

* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.12.03-1
- Update to 2026.12.03 (omarchy-pkgs 8c263bce).

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.11.24.1-1
- Package for Omadora, mirroring omacom/omarchy-pkgs 78b5ca75.
