# Mirrors omacom/omarchy-pkgs pkgbuilds/omarchy (pkgbuilds/omarchy-dev for a
# quattro pin) over the assembled Fedora tree (fedora/build/assemble:
# overrides, patches and exclusions applied). build-srpm fills @VERSION@ and
# @RELEASE@.
#
# Hard dependencies follow the PKGBUILD's: only packages whose removal would
# brick the desktop. The kickstart installs the full default package set from
# install/omarchy-base.packages through fedora/packages/map.tsv.

%global omarchy_version @VERSION@
%global omarchy_release @RELEASE@

%global debug_package %{nil}
# Fedora clamps every file's mtime to the %%changelog date, which never moves,
# so each build installs the shell's QML and JS with the same timestamp.
# Quickshell's QML disk cache (~/.cache/quickshell/qmlcache) trusts that
# timestamp and keeps running the previous release's compiled code after an
# update: the background plugin failed to load and the wallpaper went blank.
%global source_date_epoch_from_changelog 0
%global __brp_python_bytecompile %{nil}
%global __brp_mangle_shebangs %{nil}

# Commands omarchy-settings ships, because they are needed before this package
# or must outlive it.
%global settings_commands omarchy-debug omarchy-debug-idle omarchy-upload-log omarchy-sudo-passwordless omarchy-security-functions

Name:           omarchy
Version:        %{omarchy_version}
Release:        %{omarchy_release}%{?dist}
Summary:        Beautiful, modern and opinionated Hyprland desktop by DHH, on Fedora
License:        MIT
URL:            https://github.com/JersyJ/omadora
Source0:        omarchy-%{omarchy_version}.tar.gz
BuildArch:      noarch
# The check section validates the polkit actions
BuildRequires:  /usr/bin/xmllint

Requires:       omarchy-settings = %{version}-%{release}
Requires:       omarchy-security-functions
Requires:       omadora-repos
# Wayland / Hyprland core
Requires:       hyprland
Requires:       quickshell
# Our own uwsm build (fedora/rpm/uwsm): it ships uwsm-app, which Omarchy
# launches every app through.
Requires:       uwsm >= 0.27.0
Requires:       /usr/bin/uwsm-app
# omarchy-shell lists keyboard layouts with xkbcli (in Arch's libxkbcommon)
Requires:       libxkbcommon-utils
# Arch's Hyprland requires Xwayland; nett00n's does not, and X11 apps need it
Requires:       xorg-x11-server-Xwayland
# omarchy-update records the update with script(1), which Arch ships in
# util-linux and Fedora in a subpackage
Requires:       util-linux-script
# Commands Arch ships inside packages every install has, and Fedora splits out
# (found by comparing the commands Omarchy calls with an installed machine):
# openssl checks T3 Code's download; pactl sets volume, outputs and inputs;
# pw-dump and pw-link serve the speaker tuning; v4l2-ctl lists webcams.
Requires:       openssl
Requires:       pulseaudio-utils
Requires:       pipewire-utils
Requires:       v4l-utils
# The login screen (default/splash/greeter) runs under greetd. Omadora keeps
# Plymouth in a dracut initramfs, so not the PKGBUILD's sway, seatd,
# wlroots0.20 and inotify-tools: they run upstream's initramfs boot splash.
Requires:       greetd
Requires:       xdg-desktop-portal-hyprland
# Audio / auth / portal essentials
Requires:       wireplumber
Requires:       pipewire
Requires:       gnome-keyring
# Required by omarchy-* scripts and omarchy-shell
Requires:       gum
Requires:       jq
Requires:       git
Requires:       perl-interpreter
# omarchy-network-speedtest runs its client (/usr/lib/omarchy/speedtest)
Requires:       omarchy-speedtest
# The theme intro videos and background stills ship on their own (upstream's
# tree has no themes/*/backgrounds any more). The minimum versions carry the
# intros and stills the omarchy migrations stage.
Requires:       omarchy-themes-intros >= 2026.11.18
Requires:       omarchy-themes-backgrounds >= 2026.11.25
# Fedora splits Perl's core modules out of perl-interpreter; Arch's perl has
# them all. Clipboard history, omarchy-menu-select and omarchy-menu-input build
# JSON with these, and omarchy-games-retro-install uses the open pragma.
Requires:       perl(Encode)
Requires:       perl(JSON::PP)
Requires:       perl(open)
# Arch's tesseract depends on its orientation and script detection data
# (tesseract-data-osd); Fedora's does not, so tesseract --psm 0/1 would fail.
Requires:       (tesseract-osd if tesseract)
# Arch's sushi (Nautilus's space-bar preview) depends on gjs, which runs it;
# Fedora's does not, so the preview fails to start.
Requires:       (gjs if sushi)
# Arch's linux-firmware carries all of Intel's Wi-Fi and Bluetooth firmware;
# Fedora splits them out of linux-firmware. The ZBook's Wi-Fi 7 BE211 needs
# iwlwifi-mld-firmware and its CNVi Bluetooth iwlbluetooth-firmware.
Requires:       iwlwifi-mld-firmware
Requires:       iwlbluetooth-firmware
# Arch's networkmanager carries its Wi-Fi and Bluetooth plugins and depends on
# wpa_supplicant; Fedora splits each plugin out (NetworkManager-wifi brings
# wpa_supplicant). Without it NetworkManager leaves the Wi-Fi card unmanaged.
Requires:       NetworkManager-wifi
Requires:       NetworkManager-bluetooth
# Package management (pacman and pacman-contrib on Arch)
Requires:       dnf5
# omarchy-pkg-add-curated calls pkexec, which reads the polkit actions this
# package ships
Requires:       polkit
# omarchy-provision-user sets up the user directories with it
Requires:       xdg-user-dirs
# System font the UI assumes
Requires:       ttf-jetbrains-mono-nerd-basic
# Snapshots (omarchy-boot on Arch: Limine, its hooks and snapper; Fedora boots
# with GRUB)
Requires:       snapper

%description
The Omarchy runtime: every omarchy command, the install, hardware and
migration scripts, the themes and icon sets, the Quickshell desktop shell,
and Omadora's Fedora package map, installed under /usr/share/omarchy with the
commands in /usr/bin.

%prep
%setup -q -n omarchy-%{omarchy_version}

%build
# Nothing to build.

%install
share=%{buildroot}%{_datadir}/omarchy
install -d %{buildroot}%{_bindir} "$share/bin"

: >%{_builddir}/omarchy.files
for command in bin/*; do
  [[ -f $command ]] || continue
  name=$(basename "$command")
  case " %{settings_commands} " in
    *" $name "*) continue ;;
  esac
  install -m 0755 "$command" %{buildroot}%{_bindir}/"$name"
  ln -s %{_bindir}/"$name" "$share/bin/$name"
  printf '%%s\n' %{_bindir}/"$name" %{_datadir}/omarchy/bin/"$name" >>%{_builddir}/omarchy.files
done

cp -a install themes migrations shell "$share/"
# The background stills, intro videos and loops ship from
# omarchy-themes-backgrounds, omarchy-themes-intros and omarchy-themes-loops
# into these same directories, so no file belongs to two packages.
rm -rf "$share"/themes/*/backgrounds
# Icon sets for the app launcher and dock, picked apart from the theme.
cp -a icons "$share/"
install -m 0644 version "$share/version"

# Omarchy's polkit actions, as the PKGBUILD ships them, with one change: each
# action upstream lets the active session run without a password asks for an
# administrator's instead, kept for a few minutes (auth_admin_keep). On company
# laptops installing software as root takes the admin password. The check
# section fails the build on any passwordless default left, should upstream
# change the file.
install -d %{buildroot}%{_datadir}/polkit-1/actions
for policy in default/polkit/*.policy; do
  [[ -f $policy ]] || continue
  sed -E \
    -e 's#<allow_active>(yes|auth_self|auth_self_keep)</allow_active>#<allow_active>auth_admin_keep</allow_active>#' \
    -e 's#<allow_(any|inactive)>(yes|auth_self|auth_self_keep)</allow_\1>#<allow_\1>auth_admin</allow_\1>#' \
    -e 's#^<policyconfig>$#<!-- Omadora: every action asks for an administrator password; those upstream lets the active session run without one use auth_admin_keep. -->\n&#' \
    "$policy" >%{buildroot}%{_datadir}/polkit-1/actions/"${policy##*/}"
  chmod 0644 %{buildroot}%{_datadir}/polkit-1/actions/"${policy##*/}"
done

# Omadora's runtime data: the Arch-to-Fedora package map the omarchy-pkg-*
# helpers read, and which commits this build came from.
install -d "$share/fedora/packages"
install -m 0644 fedora/packages/map.tsv "$share/fedora/packages/map.tsv"
install -m 0644 fedora/build-info "$share/fedora/build-info"
install -m 0644 fedora/pkg.sh "$share/fedora/pkg.sh"


# New users are already on this layout, so their migration markers are seeded.
install -d %{buildroot}%{_sysconfdir}/skel/.local/state/omarchy/migrations
for migration in migrations/*.sh; do
  : >%{buildroot}%{_sysconfdir}/skel/.local/state/omarchy/migrations/"$(basename "$migration")"
done

%check
# Every default of every shipped action asks for an administrator, or denies.
for policy in %{buildroot}%{_datadir}/polkit-1/actions/*.policy; do
  if grep -En '<allow_(any|inactive|active)>' "$policy" | grep -Ev '>(no|auth_admin|auth_admin_keep)</allow_'; then
    echo "$policy: a polkit default above does not ask for an administrator" >&2
    exit 1
  fi
  # Upstream's own auth_admin actions (fingerprint setup) stay as they are.
  actions=$(grep -c '<action ' "$policy")
  kept=$(grep -Ec '<allow_active>auth_admin(_keep)?</allow_active>' "$policy")
  if (( actions != kept )); then
    echo "$policy: $kept of $actions actions ask the active session for an administrator" >&2
    exit 1
  fi
done
# The curated helper's root half matches its actions by this path.
grep -q 'exec.path">%{_bindir}/omarchy-pkg-add-curated<' \
  %{buildroot}%{_datadir}/polkit-1/actions/org.omarchy.pkg-add-curated.policy
xmllint --noout %{buildroot}%{_datadir}/polkit-1/actions/*.policy

%files -f %{_builddir}/omarchy.files
%license LICENSE
%dir %{_datadir}/omarchy
%dir %{_datadir}/omarchy/bin
%{_datadir}/omarchy/install
%{_datadir}/omarchy/themes
%{_datadir}/omarchy/icons
%{_datadir}/omarchy/migrations
%{_datadir}/omarchy/shell
%{_datadir}/omarchy/version
%{_datadir}/omarchy/fedora
%{_datadir}/polkit-1/actions/*.policy
%dir %{_sysconfdir}/skel/.local/state/omarchy/migrations
%{_sysconfdir}/skel/.local/state/omarchy/migrations/*

%changelog
* Mon Oct 12 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - @VERSION@-@RELEASE@
- Package omarchy for Omadora from the assembled Fedora tree.
