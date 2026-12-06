# Enable services only. Installs are followed by reboot, so don't start/reload
# daemons mid-install. The firewall and hardware-gated services stay in their own scripts.
# CUPS and Docker are socket-activated so neither daemon stays resident until
# needed. Kill one runaway app scope (systemd-oomd.service) instead of letting
# reclaim thrashing take the whole session down; [Install] pulls in
# systemd-oomd.socket via Also=.
# Fedora fork: two of upstream's units are left out. Arch's
# linux-modules-cleanup.service has no Fedora counterpart (kernel-install
# removes old modules with their kernel). omarchy-shutdown-ramfs.timer starts
# mkinitcpio's shutdown-ramfs generation; Fedora's dracut-shutdown.service
# unpacks the existing initramfs at shutdown and builds nothing. Omadora keeps
# SDDM as its login screen instead of upstream's greetd.
systemctl enable \
  cups.socket \
  cups.path \
  avahi-daemon.service \
  docker.socket \
  systemd-resolved.service \
  NetworkManager.service \
  power-profiles-daemon.service \
  sddm.service \
  systemd-oomd.service

# Don't let network-online.target hold up graphical.target waiting for
# DHCP/Wi-Fi association. Nothing in the session needs to block on the network.
# Mirrors the systemd-networkd-wait-online mask in install/hardware/network.sh.
systemctl mask NetworkManager-wait-online.service

# Fedora fork: daily security updates (company compliance, /etc/dnf/automatic.conf)
# and GRUB entries that follow the snapper snapshots.
systemctl enable dnf5-automatic.timer grub-btrfsd.service
