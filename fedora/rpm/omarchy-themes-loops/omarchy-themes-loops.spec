# Mirrors omacom/omarchy-pkgs pkgbuilds/omarchy-themes-loops (2026.12.23.1-1).

Name:           omarchy-themes-loops
Version:        2026.12.23.1
Release:        1%{?dist}
Summary:        Live background loops for the Omarchy themes
License:        MIT
URL:            https://github.com/omacom/omarchy-themes-loops
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildArch:      noarch

%description
The looping background videos for the built-in Omarchy themes. Each
<theme>/<name>.mp4 is installed to
/usr/share/omarchy/themes/<theme>/backgrounds/loops/<name>.mp4, where OWE plays
it in place of the still of the same name while animations are on and the
machine runs on AC power.

%prep
%autosetup

%build

%install
# dirname, not the PKGBUILD's ${loop%%/*}: rpm would halve the %%.
for loop in */*.mp4; do
  theme=$(dirname "$loop")
  install -D -m 0644 "$loop" "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds/loops/${loop#*/}"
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
%{_datadir}/omarchy/themes/*/backgrounds/loops

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.12.23.1-1
- Update to 2026.12.23.1, following omarchy-pkgs 469d9e8d.

* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.11.30-1
- Update to 2026.11.30 (omarchy-pkgs 8c263bce).

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.11.22-1
- Package for Omadora, mirroring omacom/omarchy-pkgs 78b5ca75.
