# Mirrors omacom/omarchy-pkgs pkgbuilds/omarchy-local-ai (0.27.0-1).
#
# A Python engine (standard library only) and the recipe catalog it reads from
# its own install directory, so the two ship as one tree under
# /usr/share/omarchy-local-ai. Nothing is compiled.
#
# Two Fedora patches. The model units label their weights for containers, which
# SELinux (enforcing on Omadora) otherwise keeps them from reading; that one
# belongs upstream, drop it once omacom/omarchy-local-ai takes it. And use
# raises the GPU memory limit through omarchy-boot-cmdline, on Omadora's GRUB
# command line, instead of a Limine drop-in and limine-mkinitcpio; that one is
# Omadora's own.

%global debug_package %{nil}
# The engine runs as the desktop user, who can't write __pycache__ here; Arch
# ships no bytecode either.
%global __brp_python_bytecompile %{nil}

Name:           omarchy-local-ai
Version:        0.27.0
Release:        1%{?dist}
Summary:        Run open models locally for Omarchy's coding agents, with curated recipes per machine
License:        MIT
URL:            https://github.com/omacom/omarchy-local-ai
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
Patch0:         omarchy-local-ai-selinux-volume-label.patch
Patch1:         omarchy-local-ai-grub-cmdline.patch
BuildArch:      noarch
# %%check runs the engine's offline catalog validation, as upstream's check() does.
BuildRequires:  python3
Requires:       python3
Requires:       systemd
# Arch optdepends: offered, not installed. bin/omarchy-models installs them the
# first time a model is set up, and Omarchy's base package set has them too.
Suggests:       podman
Suggests:       crun

%description
The engine behind `omarchy models`: it sets up and runs open models for
Omarchy's coding agents as rootless Podman containers driven by systemd user
Quadlet units, from a curated catalog of recipes measured per machine.

%prep
%autosetup -p1 -n %{name}-%{version}

%build
# Nothing to build.

%install
# The engine finds its catalog next to its real path, so /usr/bin holds only a
# symlink into the tree.
install -d %{buildroot}%{_datadir}/%{name}
cp -a catalog.toml best.toml recipes runtimes reviews measurements %{buildroot}%{_datadir}/%{name}/
install -m 0644 agent_local.py %{buildroot}%{_datadir}/%{name}/agent_local.py
install -m 0755 omarchy-local-ai %{buildroot}%{_datadir}/%{name}/omarchy-local-ai
install -d %{buildroot}%{_bindir}
ln -s ../share/%{name}/omarchy-local-ai %{buildroot}%{_bindir}/%{name}

%check
./omarchy-local-ai validate .

%files
%license LICENSE
%doc README.md docs/engine.md
%{_bindir}/%{name}
%{_datadir}/%{name}

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.27.0-1
- Update to 0.27.0, following omarchy-pkgs 469d9e8d; both Fedora patches
  remade.

* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.22.0-1
- Update to 0.22.0, mirroring omarchy-pkgs; both Fedora patches remade.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.16.1-1.1
- Raise the GPU memory limit on the GRUB command line through
  omarchy-boot-cmdline.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.16.1-1
- Package omarchy-local-ai 0.16.1 for Omadora, with the model mounts labeled
  for SELinux.
