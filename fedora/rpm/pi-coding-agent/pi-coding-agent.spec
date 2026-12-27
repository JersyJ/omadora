# Mirrors omacom/omarchy-pkgs pkgbuilds/pi-coding-agent (1.11.0-1): upstream's
# Bun release build under /usr/lib/pi-coding-agent, with a /usr/bin/pi wrapper.
# Fedora's own pi-coding-agent (0.80.3, a Node build) has the same name; this
# EVR is higher, so dnf takes ours from the COPR.

# The binary is a Bun executable with its JavaScript appended; stripping or
# any other rewrite breaks it. Ship the release tree byte for byte.
%global debug_package %{nil}
%global __strip /bin/true
%global __brp_check_rpaths %{nil}
%global _build_id_links none
%global __brp_mangle_shebangs_exclude_from ^%{_prefix}/lib/pi-coding-agent/

Name:           pi-coding-agent
Version:        1.11.0
Release:        1%{?dist}
Summary:        Pi, a terminal coding agent that works with any model provider
License:        MIT
URL:            https://pi.dev
Source0:        https://github.com/earendil-works/pi/releases/download/v%{version}/pi-linux-x64.tar.gz#/pi-%{version}-x86_64.tar.gz
Source1:        https://raw.githubusercontent.com/earendil-works/pi/v%{version}/LICENSE#/LICENSE-%{version}

ExclusiveArch:  x86_64
# The PKGBUILD depends on glibc only. Automatic dependencies would add libxcb
# for the X11 clipboard module and a shell for an example's build script.
AutoReqProv:    no

Requires:       glibc

%description
Pi is a terminal coding agent that works with any model provider. This is
upstream's self-contained Bun build, with its themes, docs, examples and
native modules beside the binary.

%prep
%setup -q -c -T -n %{name}-%{version}
tar -xzf "%{SOURCE0}"

%build
# Nothing to build: the release binary.

%install
# Pi reads its themes, docs and native modules from beside the binary.
install -d %{buildroot}%{_prefix}/lib %{buildroot}%{_bindir}
cp -r --no-preserve=ownership pi %{buildroot}%{_prefix}/lib/pi-coding-agent
install -D -m 0644 "%{SOURCE1}" %{buildroot}%{_licensedir}/%{name}/LICENSE

# dnf updates this install, so Pi's own check for a newer release would only
# point at a `pi update` that cannot replace it.
cat >%{buildroot}%{_bindir}/pi <<'WRAPPER'
#!/bin/sh
export PI_SKIP_VERSION_CHECK=1
exec /usr/lib/pi-coding-agent/pi "$@"
WRAPPER
chmod 0755 %{buildroot}%{_bindir}/pi

%files
%license %{_licensedir}/%{name}/LICENSE
%{_bindir}/pi
%{_prefix}/lib/pi-coding-agent

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.11.0-1
- Update to 1.11.0, following omarchy-pkgs 469d9e8d.

* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.8.0-1
- Update to 1.8.0, mirroring omarchy-pkgs.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.6.1-1
- Package for Omadora, mirroring omarchy-pkgs.
