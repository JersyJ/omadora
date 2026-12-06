echo "Replace SDDM with greetd's login screen"

# Fedora fork: upstream's migration also replaces Plymouth with its initramfs
# boot splash (sway, seatd, wlroots0.20, mkinitcpio). Omadora keeps Plymouth in
# a dracut initramfs, so only the login screen changes here, and it never turns
# on autologin: Omadora's omarchy-system-login carries over only SDDM's user.

# omarchy-settings ships the sessions' PAM service (/etc/pam.d/omarchy-login),
# which the greetd configuration names, and can land after the omarchy package
# carrying this migration.
if [[ ! -f /etc/pam.d/omarchy-login ]]; then
  echo "Waiting for omarchy-settings with the greetd login screen"
  exit 75
fi

# The omarchy package requires greetd; this covers an install that skipped it.
omarchy-pkg-add greetd

# greetd takes over as the display manager, for whoever SDDM signed in. Its
# alias replaces SDDM's before SDDM is disabled: a failed switch leaves SDDM
# intact, and a retry after the switch is harmless. Neither daemon is stopped,
# so this session keeps working until the next boot.
if systemctl is-enabled --quiet sddm.service 2>/dev/null; then
  sudo omarchy-system-login --from-sddm
  sudo systemctl enable --force greetd.service
  if [[ $(readlink -f /etc/systemd/system/display-manager.service) != */greetd.service ]]; then
    echo "greetd did not become the display manager; SDDM stays enabled" >&2
    exit 1
  fi
  sudo systemctl disable sddm.service
  omarchy-state set reboot-required
fi

# The login screen and Plymouth's shutdown icon take their colors from the
# theme. A failure shouldn't stop the update: the next theme change tries again.
omarchy-theme-set-splash || echo "Could not color the login screen; the next theme change tries again" >&2
