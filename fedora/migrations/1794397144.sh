echo "Drop the Yaru icon theme, now that Files draws its own icons"

# Fedora fork: dnf and rpm in place of pacman. Only Yaru itself goes, and only
# when no installed package requires it (pacman -Qtt): dnf remove would take
# those with it. The dependency cleanup stays off, as pacman -Rn has it, since
# it would take whatever arrived with Yaru first.
if rpm -q --quiet yaru-icon-theme &&
  [[ -z $(dnf -q --disablerepo='*' repoquery --installed --whatrequires yaru-icon-theme --qf '%{name}\n') ]]; then
  sudo dnf -y --setopt=clean_requirements_on_remove=False remove yaru-icon-theme
fi

# Setup linked Adwaita's back and forward arrows into Yaru for Nautilus, outside
# the package, and built an icon cache for them. Once Yaru is gone and no
# package owns the folder, clear exactly those and any folders left empty.
# Fedora's Yaru ships both arrows and a ghost cache, so rpm usually took them
# with the package already.
yaru=/usr/share/icons/Yaru
if [[ -d $yaru && ! -e $yaru/index.theme ]] && ! rpm -qf --quiet "$yaru" &>/dev/null; then
  for icon in go-previous-symbolic go-next-symbolic; do
    link="$yaru/scalable/actions/$icon.svg"
    if [[ -L $link && $(readlink "$link") == "/usr/share/icons/Adwaita/symbolic/actions/$icon.svg" ]]; then
      sudo rm -f "$link"
    fi
  done

  sudo rm -f "$yaru/icon-theme.cache"

  for dir in "$yaru/scalable/actions" "$yaru/scalable" "$yaru"; do
    if [[ -d $dir ]]; then
      sudo rmdir --ignore-fail-on-non-empty "$dir"
    fi
  done
fi

# GTK and Qt apps that named a Yaru colour, Omarchy's old default, get the
# Adwaita icons every theme uses now. An icon theme the user picked themselves
# stays, and so
# does the rest of their GTK appearance. Without a session bus the setting waits
# for the next theme switch; GTK falls back to Adwaita for it meanwhile.
if [[ -n ${DBUS_SESSION_BUS_ADDRESS:-} && $(gsettings get org.gnome.desktop.interface icon-theme) == "'Yaru"* ]]; then
  gsettings set org.gnome.desktop.interface icon-theme "Adwaita"
fi

qt_config="${XDG_CONFIG_HOME:-$HOME/.config}/qtengine/config.json"
if [[ -f $qt_config && $(jq -r '.theme.iconTheme // empty' "$qt_config") == Yaru* ]]; then
  omarchy-theme-set-qt
fi
