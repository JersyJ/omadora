echo "Replace Nautilus with Files as the file manager"

# Fedora fork: dnf and rpm in place of pacman. Differences from Arch:
# - Fedora splits libnautilus-extension out into nautilus-extensions, which the
#   extensions link against. Removing it would take Dropbox: its Fedora RPM,
#   nautilus-dropbox, is Dropbox itself (/usr/bin/dropbox) and needs only that
#   library, where Arch keeps dropbox and drops just the extension. So the
#   library and the extensions stay; without Nautilus they load nowhere, and
#   the orphan cleanup after the migrations takes the library once nothing
#   needs it.
# - The map installs sushi with gjs. gjs stays, other apps may run on it.
# rpm -q --whatprovides names the installed package, so a replacement that
# provides nautilus counts as Nautilus.
nautilus_packages=()
for package_name in nautilus nautilus-python sushi; do
  if installed=$(rpm -q --qf '%{NAME}\n' --whatprovides "$package_name" 2>/dev/null); then
    mapfile -t -O "${#nautilus_packages[@]}" nautilus_packages <<<"$installed"
  fi
done

# Whatever needs these, all the way up, goes with them, as pacman -Rc has it
# and dnf remove does on its own: papers-nautilus and other extensions that
# need Nautilus itself. Anything else that needs it, like GNOME's classic
# session, keeps it, and Files stays out: both own
# org.freedesktop.FileManager1.service.
removing=()
needed_by=""
if (( ${#nautilus_packages[@]} )); then
  mapfile -t removing < <(
    {
      printf '%s\n' "${nautilus_packages[@]}"
      IFS=,
      dnf -q --disablerepo='*' repoquery --installed --recursive --whatrequires "${nautilus_packages[*]}" --qf '%{name}\n'
    } | sed '/^$/d' | sort -u
  )
  needed_by=$(printf '%s\n' "${removing[@]}" | grep -v -e nautilus -e '^sushi$' || true)
fi

if [[ -n $needed_by ]]; then
  echo "Keeping Nautilus as the file manager: ${needed_by//$'\n'/, } still need it."
  echo "To switch to Files, remove those, then run: rm ~/.local/state/omarchy/migrations/1794330979.sh && omarchy-migrate"

  # The packaged mimeapps.list names Files, which can't be installed here, so
  # folders would open in whatever else claims them. Nautilus opens them,
  # unless a personal list already says what does: the desktop's own, the
  # one in ~/.config, or the older one in ~/.local/share.
  personal_lists=(
    "${XDG_CONFIG_HOME:-$HOME/.config}/hyprland-mimeapps.list"
    "${XDG_CONFIG_HOME:-$HOME/.config}/mimeapps.list"
    "${XDG_DATA_HOME:-$HOME/.local/share}/applications/mimeapps.list"
  )
  if ! grep -qs '^inode/directory=' "${personal_lists[@]}"; then
    xdg-mime default org.gnome.Nautilus.desktop inode/directory
  fi
else
  # Files comes from a repository Omadora's package map names. Fedora's own
  # folio is a GNOME notes app, which is what an unmapped name would install,
  # so until the map has Files, 75 keeps this migration pending and Nautilus
  # in place. --from-repo holds dnf to that repository, so a higher-versioned
  # Fedora package of the same name never stands in for it.
  source "$OMARCHY_PATH/fedora/pkg.sh"
  files_packages=()
  files_repos=()
  while read -r source name _; do
    case $source in
      ours | copr:* | repo:*)
        omadora_pkg_enable_repo "$source"
        files_packages+=("$name")
        files_repos+=("$(omadora_pkg_repo_section "$source")")
        ;;
      *)
        files_packages=()
        break
        ;;
    esac
  done < <(omadora_pkg_resolve folio)

  if (( ! ${#files_packages[@]} )); then
    echo "Files is not packaged for Omadora yet, so Nautilus stays the file manager for now." >&2
    exit 75
  fi

  # rpm refuses Files next to Nautilus, as both ship the FileManager1 service.
  # One transaction removes exactly what was checked above and installs Files,
  # so the desktop is never left without a file manager. The dependency
  # cleanup stays off, as pacman -Rn has it: it would take whatever arrived
  # with Nautilus first. The orphan cleanup omarchy update runs after the
  # migrations (dnf autoremove) removes what nothing needs any more.
  remove_action=()
  if (( ${#removing[@]} )); then
    remove_action=(--action=remove "${removing[@]}")
  fi
  if (( ${#removing[@]} )) || ! rpm -q --quiet "${files_packages[@]}"; then
    # shellcheck disable=SC1010 # dnf's "do" command, not the shell keyword
    sudo dnf -y --setopt=clean_requirements_on_remove=False do "${remove_action[@]}" \
      --action=install --from-repo="$(IFS=,; echo "${files_repos[*]}")" "${files_packages[@]}"
  fi

  if ! rpm -q --quiet "${files_packages[@]}"; then
    echo "Files did not install." >&2
    exit 1
  fi

  # The packaged mimeapps.list now names Files, but a personal one in ~/.config
  # still wins, so point any Nautilus association there at Files too.
  user_mimeapps="$HOME/.config/mimeapps.list"
  if [[ -f $user_mimeapps ]] && grep -q "org.gnome.Nautilus.desktop" "$user_mimeapps"; then
    sed --follow-symlinks -i 's/org\.gnome\.Nautilus\.desktop/folio.desktop/g' "$user_mimeapps"
  fi

  # A dock that still pins Nautilus pins Files instead.
  shell_json="$HOME/.config/omarchy/shell.json"
  if [[ -f $shell_json ]] && grep -q '"org.gnome.Nautilus"' "$shell_json"; then
    sed --follow-symlinks -i 's/"org\.gnome\.Nautilus"/"folio"/' "$shell_json"
  fi
fi
