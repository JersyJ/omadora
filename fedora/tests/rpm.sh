#!/bin/bash

# Build the packages Omadora makes from this repository (omarchy,
# omarchy-settings, omadora-repos) and install them into this machine.
#
# Run as root in a disposable Fedora container (CI uses fedora:45). It packs
# each SRPM with fedora/rpm/build-srpm exactly as COPR does, rebuilds it, then
# installs the three RPMs with the repositories from fedora/repos, which
# exercises their dependencies, file conflicts and scriptlets.
#
# Usage: fedora/tests/rpm.sh [outdir]

set -euo pipefail
source "$(dirname "$(realpath "$0")")/../lib/common.sh"

cd "$FEDORA_ROOT"
load_lock

(( EUID == 0 )) || die "run as root in a disposable Fedora container"

out=$(realpath -m "${1:-$FEDORA_DIR/.build/rpm}")
rm -rf "$out"
mkdir -p "$out"

dnf -y -q install rpm-build rpmdevtools dnf5-plugins git-core patch rpmlint

for name in omadora-repos omarchy-settings omarchy; do
  info "Building $name"
  fedora/rpm/build-srpm "fedora/rpm/$name/$name.spec" "$out/srpm-$name"
  dnf -y -q builddep "$out/srpm-$name"/*.src.rpm
  rpmbuild --rebuild --define "_rpmdir $out" "$out/srpm-$name"/*.src.rpm
done

mapfile -t rpms < <(find "$out" -name '*.noarch.rpm' | sort)
printf '  %s\n' "${rpms[@]##*/}"

info "rpmlint (informational)"
rpmlint "${rpms[@]}" | tail -n 25 || :

info "Installing with Omadora's repositories"
install -m 0644 fedora/repos/*.repo /etc/yum.repos.d/
install -m 0644 -D -t /etc/pki/rpm-gpg/omadora fedora/repos/keys/*.asc
install -m 0644 -D -t /etc/dnf/repos.override.d fedora/repos/repos.override.d/*.repo
dnf -y -q install \
  "https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$FEDORA_RELEASE.noarch.rpm" \
  "https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$FEDORA_RELEASE.noarch.rpm"
dnf -y install --setopt=install_weak_deps=False "${rpms[@]}"

info "Checking the installed packages"
rpm -V omadora-repos omarchy-settings omarchy || die "rpm -V reports changed files"
for path in /usr/bin/omarchy /usr/share/omarchy/fedora/packages/map.tsv /etc/skel/.config/hypr \
            /usr/share/applications/chromium.desktop \
            /usr/share/plymouth/themes/omarchy/omarchy.plymouth /etc/sudoers.d/omarchy-tzupdate \
            /etc/yum.repos.d/omadora.repo /etc/dnf/versionlock.toml; do
  [[ -e $path ]] || die "missing after install: $path"
done
[[ $(stat -c %a /etc/sudoers.d/omarchy-tzupdate) == "440" ]] || die "sudoers.d file is not 0440"
visudo -c >/dev/null || die "sudoers no longer parses"
grep -q '^deny = 10' /etc/security/faillock.conf || die "faillock override not applied"
grep -q 'Theme=omarchy' /etc/plymouth/plymouthd.conf || die "plymouth override not applied"
# The company password policy: 12 characters with a digit, a lowercase and an
# uppercase letter.
for weak in Xq7vRm2pLk9 xq7vrm2plk9wt XQ7VRM2PLK9WT Xqavrmbplkcwt; do
  pwscore <<<"$weak" >/dev/null 2>&1 && die "the password policy accepts $weak"
done
pwscore <<<Xq7vRm2pLk9w >/dev/null || die "the password policy rejects a compliant password"

# Omarchy launches apps through uwsm-app, which only our uwsm build ships.
[[ $(rpm -qf --qf '%{NAME}\n' /usr/bin/uwsm-app) == "uwsm" ]] || die "/usr/bin/uwsm-app does not come from our uwsm"
python3 -c 'import xdg, dbus' || die "a Python module uwsm imports is missing"
perl -MEncode -MJSON::PP -Mopen=locale -e 1 || die "a Perl module Omarchy's scripts load is missing"

info "Checking the package helpers"
omarchy-pkg-missing yay pacman-contrib && die "dropped Arch tooling should count as present"
omarchy-pkg-present yay pacman-contrib || die "omarchy-pkg-present fails on dropped packages"
omarchy-pkg-present fd && die "fd (fd-find) should not be installed yet"
omarchy-pkg-add fd ttf-jetbrains-mono-nerd-basic || die "omarchy-pkg-add failed"
rpm -q --quiet fd-find || die "omarchy-pkg-add fd did not install fd-find"
omarchy-pkg-present fd ttf-jetbrains-mono-nerd-basic || die "omarchy-pkg-present misses what was just added"
# Any package the map still marks todo must fail, and say why.
todo_pkg=$(awk -F'\t' '!/^#/ && $3 == "todo" { print $1; exit }' fedora/packages/map.tsv)
if [[ -n $todo_pkg ]]; then
  if omarchy-pkg-add "$todo_pkg" 2>/tmp/todo.err; then
    die "a todo package ($todo_pkg) must fail"
  fi
  grep -qF "Not packaged for Omadora yet: $todo_pkg" /tmp/todo.err || die "a todo package must say which package failed and why"
fi
omarchy-pkg-drop fd || die "omarchy-pkg-drop failed"
rpm -q --quiet fd-find && die "omarchy-pkg-drop fd left fd-find installed"
# The menu's guards find a mise tool by the command map.tsv names, not its id.
stub=$(mktemp -d)
ln -s /usr/bin/true "$stub/hey"
guard() {
  bash -c 'source /usr/share/omarchy/fedora/pkg.sh; omadora_pkg_cache_load; omadora_pkg_cached_present hey-cli'
}
PATH="$stub:$PATH" guard || die "the menu guard misses a mise tool whose command is on PATH"
guard && die "the menu guard finds a mise tool whose command is not on PATH"
rm -rf "$stub"

info "Checking the curated installs' polkit actions"
policy=/usr/share/polkit-1/actions/org.omarchy.pkg-add-curated.policy
xmllint --noout "$policy" || die "the curated policy is not well-formed XML"
grep -E '<allow_(any|inactive|active)>' "$policy" | grep -Ev '>(no|auth_admin|auth_admin_keep)<' &&
  die "a curated action lets someone install without an administrator password"
(( $(grep -c '<allow_active>auth_admin_keep</allow_active>' "$policy") == $(grep -c '<action ' "$policy") )) ||
  die "not every curated action asks the active session for an administrator"
# The root half refuses a mise tool, which would land in root's home, and a
# name the policy does not list.
omarchy-pkg-add-curated claude-code 2>/tmp/curated.err && die "the root half installs a mise tool as root"
grep -q 'installs with mise as the user' /tmp/curated.err || die "the root half does not say why it refuses a mise tool"
omarchy-pkg-add-curated fd 2>/dev/null && die "the root half installs a name its policy does not list"

info "Packages build and install"
