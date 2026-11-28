echo "Keep Papers and xdg-user-dirs through orphan cleanup"

# 1794351944 and 1794393156 install these with omarchy-pkg-add, which leaves a
# package that is already there marked as a dependency. Both are base
# packages, so install what is missing and mark both as installed by the user,
# as a fresh install has them.
# Fedora fork: dnf in place of pacman. dnf's reasons for a package that came
# with another are "Dependency" and "Weak Dependency", and dnf autoremove, the
# orphan cleanup, removes either once nothing needs it.
omarchy-pkg-add papers xdg-user-dirs

mapfile -t dependency_packages < <(
  dnf -q --disablerepo='*' repoquery --installed --qf '%{name} %{reason}\n' papers xdg-user-dirs |
    awk '$NF == "Dependency" { print $1 }'
)

if (( ${#dependency_packages[@]} )); then
  sudo dnf -y mark user "${dependency_packages[@]}"
fi
