# greetd shows the login screen (default/splash/greeter). Until someone names
# the user it signs in, it offers the first person's account.
#
# Fedora fork: the kickstart names the user (fedora/bin/kickstart), and
# Omadora's omarchy-system-login never turns on autologin. --force takes over
# the display-manager.service alias from a display manager another package
# enabled (Fedora's presets enable SDDM or GDM when they are installed).
omarchy-system-login --reset
systemctl enable --force greetd.service
