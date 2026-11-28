# Fedora fork: upstream starts building this machine's pacman keyring here, for
# post-install/pacman.sh to move into place. RPM verifies signatures with the
# keys each repository file names (omadora-repos ships them), so there is no
# keyring to build. install/config/all.sh still runs this file, so it stays.
:
