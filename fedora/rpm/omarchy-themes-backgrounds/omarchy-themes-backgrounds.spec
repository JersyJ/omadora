# Mirrors omacom/omarchy-pkgs pkgbuilds/omarchy-themes-backgrounds (2026.12.23.1-1).

Name:           omarchy-themes-backgrounds
Version:        2026.12.23.1
Release:        1%{?dist}
Summary:        Background stills for the Omarchy themes
License:        MIT
URL:            https://github.com/omacom/omarchy-themes-backgrounds
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildArch:      noarch
# The stills moved here from the omarchy RPM. Older omarchy builds
# (4.0.0.r6971.g492b883 and before) still ship the same files; 4.6.0.r8438
# and later sort above 4.6.0 and don't.
Conflicts:      omarchy < 4.6.0

%description
The background stills for the built-in Omarchy themes. Each <theme>/<name> is
installed to /usr/share/omarchy/themes/<theme>/backgrounds/<name>, where the
omarchy theme commands pick them up. Upstream's omarchy tree no longer carries
themes/*/backgrounds.

%prep
%autosetup

%build

%install
# dirname, not the PKGBUILD's ${still%%/*}: rpm would halve the %%.
for still in */*; do
  theme=$(dirname "$still")
  install -D -m 0644 "$still" "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds/${still#*/}"
done

%files
%license LICENSE
%doc README.md
# Like the PKGBUILD this does not depend on omarchy, so it co-owns the theme
# directories it fills. The intros/ and loops/ subdirectories inside
# backgrounds/ belong to omarchy-themes-intros and omarchy-themes-loops.
%dir %{_datadir}/omarchy
%dir %{_datadir}/omarchy/themes
%dir %{_datadir}/omarchy/themes/*
%dir %{_datadir}/omarchy/themes/*/backgrounds
%{_datadir}/omarchy/themes/*/backgrounds/*

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.12.23.1-1
- Update to 2026.12.23.1, following omarchy-pkgs 469d9e8d.

* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.12.01-1
- Update to 2026.12.01 (omarchy-pkgs 8c263bce).

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.11.25-1.1
- Conflict with omarchy before 4.6.0, which still ships the stills.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 2026.11.25-1
- Package for Omadora, mirroring omacom/omarchy-pkgs 78b5ca75.
