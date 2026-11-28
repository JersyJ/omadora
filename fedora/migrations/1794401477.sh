echo "Bring back Ghostscript, removed along with Nautilus"

# Fedora fork: the first Nautilus migration never shipped on Omadora, so
# nothing removed Ghostscript here. It is a base package now, though, which a
# fresh install has as installed by the user, while an older install has it
# only as a dependency (of libcupsfilters). Install it where it is missing,
# and dnf mark keeps it through the orphan cleanup, as pacman -D --asexplicit
# does.
omarchy-pkg-add ghostscript

if [[ $(dnf -q --disablerepo='*' repoquery --installed --qf '%{reason}\n' ghostscript) == *Dependency ]]; then
  sudo dnf -y mark user ghostscript
fi
