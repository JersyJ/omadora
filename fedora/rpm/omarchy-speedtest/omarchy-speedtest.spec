# Mirrors omacom/omarchy-pkgs pkgbuilds/omarchy-speedtest (0.2.4-1).

# The PKGBUILD builds with !debug; like the other Go recipes, no debuginfo
# subpackage.
%global debug_package %{nil}

Name:           omarchy-speedtest
Version:        0.2.4
Release:        1%{?dist}
Summary:        Omarchy's network speed test client
License:        MIT
URL:            https://github.com/omacom/omarchy-speedtest
# The module uses only the standard library (no go.sum), so there is nothing
# to vendor and the recipe has no go-vendor marker.
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
# go.mod asks for Go 1.27 (encoding/json/v2).
BuildRequires:  golang >= 1.27
# -linkmode external links through gcc.
BuildRequires:  gcc

%description
Measures download or upload speed against speed.omarchy.org. It is what
omarchy-network-speedtest and the speed test panel of the Omarchy shell run.

%prep
%autosetup

%build
# Fail instead of fetching a newer toolchain or a module from the network.
export GOTOOLCHAIN=local GOPROXY=off
export GOFLAGS='-buildmode=pie -trimpath -mod=readonly -modcacherw'
# makepkg strips the binary after the build; with no debuginfo subpackage rpm
# does not, so -s -w does it here.
go build -ldflags "-s -w -linkmode external -extldflags '%{build_ldflags}' -X main.version=%{version}" -o omarchy-speedtest .

%check
export GOTOOLCHAIN=local GOPROXY=off
go test ./...

%install
# omarchy-network-speedtest execs this exact path, so it is /usr/lib and not
# %%{_libdir} (/usr/lib64 on x86_64).
install -D -m 0755 omarchy-speedtest %{buildroot}%{_prefix}/lib/omarchy/speedtest

%files
%license LICENSE
%doc README.md
%dir %{_prefix}/lib/omarchy
%{_prefix}/lib/omarchy/speedtest

%changelog
* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.2.4-1
- Package for Omadora, mirroring omacom/omarchy-pkgs 78b5ca75.
