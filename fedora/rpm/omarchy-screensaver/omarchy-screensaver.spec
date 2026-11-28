# Mirrors omacom/omarchy-pkgs pkgbuilds/omarchy-screensaver (1.3.1-1).

# The PKGBUILD builds with !debug; like the other Rust recipes, no debuginfo
# subpackage.
%global debug_package %{nil}

Name:           omarchy-screensaver
Version:        1.3.1
Release:        1%{?dist}
Summary:        Native Wayland screensaver for Omarchy
# The app is MIT; foldhash (Zlib) is the only linked crate with no MIT option.
License:        MIT AND Zlib
URL:            https://github.com/omacom/omarchy-screensaver
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
Source1:        %{name}-vendor-%{version}.tar.gz
BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc
BuildRequires:  pkgconfig(xkbcommon)
# Finds the monospace font with fc-match when JetBrains Mono Nerd Font is not
# at Arch's /usr/share/fonts/TTF path, which it never is on Fedora.
Requires:       fontconfig

%description
A native Wayland overlay on every display that animates the Omarchy branding
text with ttfx effects. A key press, click, scroll or mouse movement dismisses
it.

%prep
%autosetup -a 1

%build
export CARGO_TARGET_DIR=target
cargo build --frozen --release

%install
# omarchy-launch-screensaver execs this exact path, so it is /usr/lib and not
# %%{_libdir} (/usr/lib64 on x86_64).
install -D -m 0755 target/release/omarchy-launch-screensaver %{buildroot}%{_prefix}/lib/%{name}/omarchy-screensaver

%files
%license LICENSE
%doc README.md
%dir %{_prefix}/lib/%{name}
%{_prefix}/lib/%{name}/omarchy-screensaver

%changelog
* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.3.1-1
- Package for Omadora, mirroring omacom/omarchy-pkgs 78b5ca75.
