#!/bin/bash

# Resolve Omarchy's package set on Fedora with only the allowed repositories.
#
# Run as root in a disposable Fedora container (CI uses fedora:45). Installs
# the repo files and version locks from fedora/repos, adds RPM Fusion, then asks
# dnf to install every package upstream's x86_64 lists map to, plus the ones
# Omadora adds (fedora/packages/extra.txt), without installing anything. Fails when a package is missing or dependencies don't
# resolve, which also catches an includepkgs list that is too narrow.
#
# With --optional, it also adds the on-demand repositories (fedora/repos/
# on-demand) and resolves every package Omarchy's optional installers map to,
# instead of the base set.
#
# Packages for our COPR that have no recipe in fedora/rpm yet are skipped and
# listed; they can't resolve before they are built.
#
# Usage: fedora/tests/resolve.sh [--optional]

set -euo pipefail
source "$(dirname "$(realpath "$0")")/../lib/common.sh"

cd "$FEDORA_ROOT"
load_lock

optional=0
if [[ ${1:-} == "--optional" ]]; then
  optional=1
fi

(( EUID == 0 )) || die "run as root in a disposable Fedora container"
[[ $(rpm -E %fedora) == "$FEDORA_RELEASE" ]] || die "this is Fedora $(rpm -E %fedora); upstream.lock targets $FEDORA_RELEASE"

info "Installing repositories and version locks"
install -m 0644 fedora/repos/*.repo /etc/yum.repos.d/
install -m 0644 -D -t /etc/pki/rpm-gpg/omadora fedora/repos/keys/*.asc
install -m 0644 fedora/repos/versionlock.toml /etc/dnf/versionlock.toml
dnf -y -q install \
  "https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$FEDORA_RELEASE.noarch.rpm" \
  "https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$FEDORA_RELEASE.noarch.rpm"
install -m 0644 -D -t /etc/dnf/repos.override.d fedora/repos/repos.override.d/*.repo
if (( optional )); then
  install -m 0644 fedora/repos/on-demand/*.repo /etc/yum.repos.d/
fi
dnf versionlock list

# includepkgs must actually take effect: every package a limited repository
# offers has to match one of its patterns. A typo in a section name would
# otherwise leave a repository unrestricted without any error.
info "Checking repository limits"
mapfile -t limited < <(awk -F= '/^\[/ { section = substr($0, 2, length($0) - 2) } /^includepkgs=/ { print section "=" $2 }' \
  fedora/repos/*.repo fedora/repos/repos.override.d/*.repo fedora/repos/on-demand/*.repo)
for entry in "${limited[@]}"; do
  repo=${entry%%=*}
  read -ra patterns <<<"${entry#*=}"
  dnf repo list --enabled --quiet "$repo" 2>/dev/null | grep -q . || continue
  offered=0
  while read -r name; do
    offered=$((offered + 1))
    matched=0
    for pattern in "${patterns[@]}"; do
      # shellcheck disable=SC2053 # the pattern is a glob on purpose
      if [[ $name == $pattern ]]; then
        matched=1
        break
      fi
    done
    (( matched )) || die "$repo offers $name, which its includepkgs does not allow; the limit is not applied"
  done < <(dnf repoquery --quiet --repo "$repo" --queryformat '%{name}\n' | sort -u)
  printf '  %-60s %d packages offered\n' "$repo" "$offered"
done

# Fedora package names for everything in upstream's lists, by source.
packages=()
skipped=()
# awk does the selection: bash's read would merge the empty columns of
# dropped packages, because tab counts as whitespace.
while read -r source name; do
  if [[ $source == "ours" && ! -d fedora/rpm/$name ]]; then
    skipped+=("$name")
  else
    packages+=("$name")
  fi
done < <(awk -F'\t' -v optional="$optional" '
  NR == FNR { listed[$1] = 1; next }
  /^#/ || $1 == "arch_name" || (optional ? ($1 in listed) : !($1 in listed)) || $3 ~ /^(drop|todo|flatpak|mise:|url:)/ { next }
  { n = split($2, names, " "); for (i = 1; i <= n; i++) print $3, names[i] }' <(upstream_package_names) fedora/packages/map.tsv)

# Base mode also resolves what Omadora adds beyond upstream's lists.
if (( ! optional )); then
  mapfile -t -O "${#packages[@]}" packages < <(sed -e 's/[[:space:]]*#.*$//' -e '/^[[:space:]]*$/d' fedora/packages/extra.txt)
fi

# A vendor RPM installed from its URL must still be there.
while read -r url; do
  curl -sfI --max-time 60 "$url" >/dev/null || die "the vendor RPM at $url is gone"
  printf '  %-60s reachable\n' "$url"
done < <(awk -F'\t' -v optional="$optional" '
  NR == FNR { listed[$1] = 1; next }
  /^#/ || (optional ? ($1 in listed) : !($1 in listed)) { next }
  $3 ~ /^url:/ { print substr($3, 5) }' <(upstream_package_names) fedora/packages/map.tsv)

(( ${#packages[@]} > 0 )) || die "no packages selected"
mapfile -t packages < <(printf '%s\n' "${packages[@]}" | sort -u)

info "Resolving ${#packages[@]} packages (${#skipped[@]} skipped: not built in our COPR yet)"
(( ${#skipped[@]} == 0 )) || printf '  skipped: %s\n' "${skipped[*]}"

resolves() {
  ! grep -qE '^(Problem|No match for argument|Failed to resolve)' "$1" && grep -q '^Transaction Summary' "$1"
}

# omarchy-hyprland-titlebars requires the exact Hyprland build it was compiled
# against. When it is all that fails, say which build it needs and which one
# dnf picks instead, and how to fix it.
explain_titlebars() {
  local log=$1 rest name built picked
  local others=()

  grep -q 'omarchy-hyprland-titlebars-.* requires hyprland' "$log" || return 0
  for name in "${packages[@]}"; do
    [[ $name == "omarchy-hyprland-titlebars" ]] || others+=("$name")
  done
  rest=$(mktemp)
  dnf install --assumeno --allowerasing "${others[@]}" >"$rest" 2>&1 || true
  resolves "$rest" || return 0
  built=$(dnf repoquery --quiet --arch x86_64 --latest-limit=1 --requires omarchy-hyprland-titlebars | sed -n 's/^hyprland(x86-64) = //p') || return 0
  picked=$(awk '$1 == "hyprland" && $2 == "x86_64" { sub(/^0:/, "", $3); print $3; exit }' "$rest")
  [[ -n $built && -n $picked && $built != "$picked" ]] || return 0
  if [[ ${built%-*} == "${picked%-*}" ]]; then
    die "omarchy-hyprland-titlebars alone holds the set back: it was built against hyprland $built, and nett00n has since rebuilt Hyprland as $picked. Rebuild the plugin: the fedora-titlebars workflow does it daily on main (run it from the Actions tab to do it now), or by hand: copr-cli build-package jersyj/omadora --name omarchy-hyprland-titlebars"
  fi
  die "omarchy-hyprland-titlebars alone holds the set back: it was built against hyprland $built, but fedora/repos/versionlock.toml selects $picked. Build the plugin's recipe for that Hyprland on main (fedora-ci's copr job does it when the recipe changes; by hand: copr-cli build-package jersyj/omadora --name omarchy-hyprland-titlebars)"
}

log=$(mktemp)
dnf install --assumeno --allowerasing "${packages[@]}" >"$log" 2>&1 || true
if ! resolves "$log"; then
  cat "$log"
  explain_titlebars "$log"
  die "the package set does not resolve"
fi
sed -n '/^Transaction Summary/,/^$/p' "$log"

# Where packages come from, and anything that would touch what is installed:
# a third-party repository showing up here unexpectedly is worth a look.
info "Packages by repository"
awk '
  /^Package +Arch +Version +Repository/ { table = 1; next }
  /^Transaction Summary/ { table = 0 }
  !table { next }
  /^[A-Z][A-Za-z ]*:$/ { section = $0; next }
  /^ / && NF >= 5 && $1 != "replacing" && section != "" {
    repo = $4
    count[repo]++
    if (repo !~ /^(fedora|updates|updates-testing)$/) third[repo] = third[repo] " " $1
    if (section ~ /^(Upgrading|Replacing|Removing|Downgrading)/) touched = touched "\n  " section " " $1 " (" repo ")"
  }
  END {
    for (repo in count) printf "  %-60s %d\n", repo, count[repo]
    for (repo in third) printf "\n  %s:%s\n", repo, third[repo]
    if (touched != "") printf "\nChanges to installed packages:%s\n", touched
  }' "$log"

info "Package set resolves"
