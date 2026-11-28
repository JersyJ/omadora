# Omadora's package repositories, limits and version locks, so installed
# machines keep exactly the sources the kickstart used. Built from
# fedora/repos in the assembled tree; build-srpm fills @VERSION@ and @RELEASE@.
# fedora/repos/README.md describes each file.

%global omarchy_version @VERSION@
%global omarchy_release @RELEASE@

Name:           omadora-repos
Version:        %{omarchy_version}
Release:        %{omarchy_release}%{?dist}
Summary:        Package repositories, limits and version locks for Omadora
License:        MIT
URL:            https://github.com/JersyJ/omadora
Source0:        omarchy-%{omarchy_version}.tar.gz
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros

Requires:       dnf5
Requires:       rpmfusion-free-release
Requires:       rpmfusion-nonfree-release
Requires(posttrans): coreutils grep

%description
The repository files Omadora installs from: its own COPR, the Hyprland COPR,
single-app COPRs, mise, Microsoft's and Google Chrome's repositories, each
limited with includepkgs to the packages Omadora takes from it; the same limits
for RPM Fusion, and Fedora's pi-coding-agent kept out; the dnf version locks
for Hyprland and Quickshell; and the on-demand repositories Omarchy's optional
installers add when needed.

%prep
%setup -q -n omarchy-%{omarchy_version}

%build
# Nothing to build.

%install
repos=fedora/repos
install -d %{buildroot}%{_sysconfdir}/yum.repos.d %{buildroot}%{_sysconfdir}/dnf/repos.override.d
install -m 0644 $repos/*.repo %{buildroot}%{_sysconfdir}/yum.repos.d/
install -m 0644 $repos/repos.override.d/*.repo %{buildroot}%{_sysconfdir}/dnf/repos.override.d/
install -m 0644 $repos/versionlock.toml %{buildroot}%{_sysconfdir}/dnf/versionlock.toml
# The same bytes as fedora-workstation-repositories' copy, so both can own it.
install -d %{buildroot}%{_sysconfdir}/default
printf 'repo_add_once="false"\n' >%{buildroot}%{_sysconfdir}/default/google-chrome
install -d %{buildroot}%{_sysconfdir}/pki/rpm-gpg/omadora
install -m 0644 $repos/keys/*.asc %{buildroot}%{_sysconfdir}/pki/rpm-gpg/omadora/
install -D -m 0755 $repos/import-keys %{buildroot}%{_libexecdir}/omadora-repos/import-keys
install -d %{buildroot}%{_unitdir}/dnf5-automatic.service.d
cat >%{buildroot}%{_unitdir}/dnf5-automatic.service.d/50-omadora-import-keys.conf <<'UNIT'
# omadora-repos: trust the repositories' signing keys before the unattended
# update runs; it cannot answer dnf's key prompt.
[Service]
ExecStartPre=%{_libexecdir}/omadora-repos/import-keys
UNIT
install -d %{buildroot}%{_datadir}/omadora/repos/on-demand
install -m 0644 $repos/on-demand/*.repo %{buildroot}%{_datadir}/omadora/repos/on-demand/
install -m 0644 $repos/README.md %{buildroot}%{_datadir}/omadora/repos/README.md
install -m 0644 $repos/on-demand/README.md %{buildroot}%{_datadir}/omadora/repos/on-demand/README.md

# Chrome's %post writes its own google-chrome.repo, without our includepkgs,
# over ours unless /etc/default/google-chrome says repo_add_once="false".
# Nothing orders this package before Chrome in one transaction (the
# kickstart's), so the setting is in place before any %post runs. Lua: a
# fresh root has no shell yet.
%pretrans -p <lua>
local path = "/etc/default/google-chrome"
local file = io.open(path, "r")
local text = nil
if file then
  text = file:read("a")
  file:close()
end
local fixed, changed = (text or ""):gsub('repo_add_once="true"', 'repo_add_once="false"')
if not text or changed > 0 then
  posix.mkdir("/etc")
  posix.mkdir("/etc/default")
  file = assert(io.open(path, "w"))
  file:write(text and fixed or 'repo_add_once="false"\n')
  file:close()
end

%posttrans
# Before Chrome's repository was a base one, omarchy-pkg-add copied it in as
# omadora-google-chrome.repo, and Chrome's %post then added its own
# unlimited google-chrome.repo, which rpm keeps when this package installs
# its own file there (ours becomes .rpmnew). Ours replaces both.
repos=%{_sysconfdir}/yum.repos.d
rm -f $repos/omadora-google-chrome.repo
if [ -f $repos/google-chrome.repo.rpmnew ] && ! grep -q '^includepkgs=' $repos/google-chrome.repo; then
  mv -f $repos/google-chrome.repo.rpmnew $repos/google-chrome.repo
fi

%files
%license LICENSE
%config(noreplace) %{_sysconfdir}/yum.repos.d/*.repo
%config(noreplace) %{_sysconfdir}/dnf/repos.override.d/*.repo
%config(noreplace) %{_sysconfdir}/dnf/versionlock.toml
%config(noreplace) %{_sysconfdir}/default/google-chrome
%{_sysconfdir}/pki/rpm-gpg/omadora
%{_libexecdir}/omadora-repos/
%{_unitdir}/dnf5-automatic.service.d/50-omadora-import-keys.conf
%{_datadir}/omadora

%changelog
* Mon Oct 12 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - @VERSION@-@RELEASE@
- Package Omadora's repositories, limits and version locks.
