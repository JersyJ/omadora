# shellcheck shell=bash
# Omadora's package layer, sourced by the Fedora overrides of omarchy-pkg-*.
#
# Omarchy names Arch packages. fedora/packages/map.tsv, installed at
# /usr/share/omarchy/fedora/packages/map.tsv, says where each comes from on
# Fedora: Fedora itself, a COPR, RPM Fusion, our COPR, a vendor repository,
# a vendor's RPM by URL (which sets up the vendor's own repository), Flathub or
# mise; or that it is not needed (drop) or not packaged yet (todo).
# A name the map does not know is taken as a Fedora package name.
#
# Installed at /usr/share/omarchy/fedora/pkg.sh.

OMADORA_PKG_MAP=${OMADORA_PKG_MAP:-${OMARCHY_PATH:-/usr/share/omarchy}/fedora/packages/map.tsv}
OMADORA_ON_DEMAND_REPOS=${OMADORA_ON_DEMAND_REPOS:-/usr/share/omadora/repos/on-demand}
OMADORA_FLATHUB_URL=https://dl.flathub.org/repo/flathub.flatpakrepo

omadora_pkg_error() {
  echo -e "\033[31mError: $*\033[0m" >&2
}

omadora_as_root() {
  if (( EUID == 0 )); then
    "$@"
  else
    sudo "$@"
  fi
}

# Print "<source>\t<name>\t<note>" for every Fedora package, Flathub app or
# mise tool behind the Arch names given. drop prints nothing; todo prints one
# line with the Arch name in the name column, so readers can say which package
# is missing (bash's read merges empty tab-separated columns).
omadora_pkg_resolve() {
  local pkg row source names note name

  for pkg in "$@"; do
    # awk splits the row: bash's read would merge empty tab-separated columns.
    row=$(awk -F'\t' -v pkg="$pkg" '!/^#/ && $1 == pkg { print $3 "\x1f" $2 "\x1f" $4; exit }' "$OMADORA_PKG_MAP" 2>/dev/null)
    if [[ -z $row ]]; then
      printf 'fedora\t%s\t\n' "$pkg"
      continue
    fi
    IFS=$'\x1f' read -r source names note <<<"$row"
    case $source in
      drop) ;;
      todo) printf 'todo\t%s\t%s\n' "$pkg" "$note" ;;
      *)
        for name in $names; do
          printf '%s\t%s\t%s\n' "$source" "$name" "$note"
        done
        ;;
    esac
  done
}

# The mise tool of a mise:<tool> source without its [options], which only
# mise use needs: mise ls and mise unuse take the bare id.
omadora_pkg_mise_tool() {
  local tool=${1#mise:}
  echo "${tool%%\[*}"
}

# True when one resolved package is installed.
omadora_pkg_installed() {
  local source=$1 name=$2

  case $source in
    todo) return 1 ;;
    flatpak) flatpak info --system "$name" &>/dev/null ;;
    # --installed: a tool in the config that never installed is listed as
    # missing, not left out.
    mise:*) command -v mise &>/dev/null && mise ls --global --installed "$(omadora_pkg_mise_tool "$source")" 2>/dev/null | grep -q . ;;
    *) rpm -q --quiet "$name" ;;
  esac
}

# The repository section a dnf source needs, or nothing for Fedora's own.
omadora_pkg_repo_section() {
  local source=$1 copr

  case $source in
    copr:*)
      copr=${source#copr:}
      echo "copr:copr.fedorainfracloud.org:${copr%%/*}:${copr#*/}"
      ;;
    ours) echo "copr:copr.fedorainfracloud.org:jersyj:omadora" ;;
    repo:*) echo "${source#repo:}" ;;
  esac
}

# Make sure the repository a dnf source needs is configured, copying an
# on-demand repository file from omadora-repos when it is not.
omadora_pkg_enable_repo() {
  local section file

  section=$(omadora_pkg_repo_section "$1")
  [[ -n $section ]] || return 0
  grep -qxF "[$section]" /etc/yum.repos.d/*.repo 2>/dev/null && return 0

  file=$(grep -lxF "[$section]" "$OMADORA_ON_DEMAND_REPOS"/*.repo 2>/dev/null | head -n 1)
  if [[ -z $file ]]; then
    omadora_pkg_error "Repository '$section' is neither configured nor shipped by omadora-repos"
    return 1
  fi
  echo "Adding repository $section from $(basename "$file")"
  omadora_as_root install -m 0644 "$file" "/etc/yum.repos.d/omadora-$(basename "$file")"
}

omadora_pkg_flathub() {
  omadora_as_root flatpak remote-add --system --if-not-exists flathub "$OMADORA_FLATHUB_URL"
}

# Install every missing package behind the Arch names given.
omadora_pkg_add() {
  local source name note
  local -a dnf_names=() flatpak_ids=() mise_tools=() todo=()
  local -A repos=()

  while IFS=$'\t' read -r source name note; do
    [[ -n $source ]] || continue
    if [[ $source == "todo" ]]; then
      todo+=("$name${note:+ ($note)}")
      continue
    fi
    omadora_pkg_installed "$source" "$name" && continue
    case $source in
      flatpak) flatpak_ids+=("$name") ;;
      mise:*) mise_tools+=("${source#mise:}") ;;
      # dnf installs the vendor's RPM straight from its URL.
      url:*) dnf_names+=("${source#url:}") ;;
      *)
        dnf_names+=("$name")
        repos[$source]=1
        ;;
    esac
  done < <(omadora_pkg_resolve "$@")

  if (( ${#todo[@]} > 0 )); then
    omadora_pkg_error "Not packaged for Omadora yet: ${todo[*]}"
    return 1
  fi

  for source in "${!repos[@]}"; do
    omadora_pkg_enable_repo "$source" || return 1
  done
  if (( ${#dnf_names[@]} > 0 )); then
    omadora_as_root dnf install -y "${dnf_names[@]}" || return 1
  fi
  if (( ${#flatpak_ids[@]} > 0 )); then
    omadora_pkg_flathub || return 1
    omadora_as_root flatpak install --system -y --noninteractive flathub "${flatpak_ids[@]}" || return 1
  fi
  # Upstream's mise wrappers and declarations turn off mise's 24h release
  # cooldown, which hides every version of a tool that releases daily (amp) or
  # only prereleases (dsh).
  for name in "${mise_tools[@]}"; do
    MISE_MINIMUM_RELEASE_AGE=0 mise use --global "$name" || return 1
  done

  # pacman can fail without an error; dnf can too (a skipped broken package).
  while IFS=$'\t' read -r source name note; do
    [[ -n $source ]] || continue
    if ! omadora_pkg_installed "$source" "$name"; then
      omadora_pkg_error "Package '$name' did not install"
      return 1
    fi
  done < <(omadora_pkg_resolve "$@")
}

# True when every package behind the Arch names given is installed.
omadora_pkg_present() {
  local source name note

  while IFS=$'\t' read -r source name note; do
    [[ -n $source ]] || continue
    omadora_pkg_installed "$source" "$name" || return 1
  done < <(omadora_pkg_resolve "$@")
}

# Remove whatever is installed of the packages behind the Arch names given.
omadora_pkg_drop() {
  local source name note
  local -a dnf_names=() flatpak_ids=() mise_tools=()

  while IFS=$'\t' read -r source name note; do
    [[ -n $source && $source != "todo" ]] || continue
    omadora_pkg_installed "$source" "$name" || continue
    case $source in
      flatpak) flatpak_ids+=("$name") ;;
      mise:*) mise_tools+=("$(omadora_pkg_mise_tool "$source")") ;;
      *) dnf_names+=("$name") ;;
    esac
  done < <(omadora_pkg_resolve "$@")

  if (( ${#dnf_names[@]} > 0 )); then
    omadora_as_root dnf remove -y "${dnf_names[@]}" || return 1
  fi
  if (( ${#flatpak_ids[@]} > 0 )); then
    omadora_as_root flatpak uninstall --system -y --noninteractive "${flatpak_ids[@]}" || return 1
  fi
  # mise unuse leaves the install and its shims, and a shim on PATH reads as
  # installed to the menu's guards (omadora_pkg_cached_present).
  for name in "${mise_tools[@]}"; do
    mise unuse --global "$name" || return 1
    mise prune --yes "$name" || return 1
  done
}

# Batch mode for callers that ask many questions in one process, such as the
# Quickshell menu's guards (shell/plugins/menu/MenuModel.js): load the map and
# what is installed once, then answer without starting a process per name.
omadora_pkg_cache_load() {
  local arch source names name dir
  local -a dirs

  declare -gA OMADORA_MAP_SOURCE=() OMADORA_MAP_NAMES=() OMADORA_RPM_INSTALLED=() OMADORA_FLATPAK_INSTALLED=()
  while IFS=$'\x1f' read -r arch source names; do
    OMADORA_MAP_SOURCE[$arch]=$source
    OMADORA_MAP_NAMES[$arch]=$names
  done < <(awk -F'\t' '!/^#/ && NF >= 3 { print $1 "\x1f" $3 "\x1f" $2 }' "$OMADORA_PKG_MAP" 2>/dev/null)
  while read -r name; do
    OMADORA_RPM_INSTALLED[$name]=1
  done < <(rpm -qa --queryformat '%{NAME}\n' 2>/dev/null)
  if command -v flatpak &>/dev/null; then
    while read -r name; do
      OMADORA_FLATPAK_INSTALLED[$name]=1
    done < <(flatpak list --system --app --columns=application 2>/dev/null)
  fi
  # PATH without the agent account dispatchers, which stand in for an agent's
  # command whether it is installed or not (as omarchy-install-ai-cli skips).
  OMADORA_TOOL_PATH=""
  IFS=: read -r -a dirs <<<"$PATH"
  for dir in "${dirs[@]}"; do
    [[ $dir == "$HOME/.local/share/omarchy/agent-accounts/bin" ]] || OMADORA_TOOL_PATH+="${OMADORA_TOOL_PATH:+:}$dir"
  done
}

# omadora_pkg_present against the cache; true of no names at all.
omadora_pkg_cached_present() {
  local pkg source names name

  for pkg in "$@"; do
    source=${OMADORA_MAP_SOURCE[$pkg]-fedora}
    names=${OMADORA_MAP_NAMES[$pkg]-$pkg}
    case $source in
      drop) ;;
      todo) return 1 ;;
      flatpak)
        for name in $names; do
          [[ -n ${OMADORA_FLATPAK_INSTALLED[$name]-} ]] || return 1
        done
        ;;
      # The commands the tool puts on PATH: its id need not be one (npm:cf,
      # hey-cli). Asking mise would start a process per name.
      mise:*)
        for name in $names; do
          PATH=$OMADORA_TOOL_PATH type -P "$name" &>/dev/null || return 1
        done
        ;;
      *)
        for name in $names; do
          [[ -n ${OMADORA_RPM_INSTALLED[$name]-} ]] || return 1
        done
        ;;
    esac
  done
}
