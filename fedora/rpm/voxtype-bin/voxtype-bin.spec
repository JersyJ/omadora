# Mirrors omacom/omarchy-pkgs pkgbuilds/voxtype-bin (1.3.2-1). Same release, taken
# from Voxtype's own signed release RPM: its binaries, GGUF workers, Omarchy
# Settings plugin and data files are byte for byte the ones upstream's PKGBUILD
# installs one by one. The RPM adds a CPU-picking /usr/bin/voxtype wrapper (the
# PKGBUILD's install hook links a binary instead), the GTK4 meetings window with
# its desktop entry, icons and man pages.

%global debug_package %{nil}
%global __strip /bin/true
%global __brp_check_rpaths %{nil}
%global _build_id_links none

Name:           voxtype-bin
Version:        1.3.2
Release:        1%{?dist}
Summary:        Push-to-talk voice-to-text for Linux (pre-built binaries)
License:        MIT
URL:            https://voxtype.io
Source0:        https://github.com/peteonrails/voxtype/releases/download/v%{version}/voxtype-%{version}-1.x86_64.rpm
Source1:        https://github.com/peteonrails/voxtype/releases/download/v%{version}/voxtype-%{version}-1.x86_64.rpm.asc
# Voxtype's CI release signing key, 9CCF7915B750CAE8B095ED1AA3FC9F33FD209279
# (the one upstream's PKGBUILD lists in validpgpkeys).
Source2:        voxtype-release-signing.asc

ExclusiveArch:  x86_64
AutoReqProv:    no
Provides:       voxtype = %{version}-%{release}
Conflicts:      voxtype

BuildRequires:  gnupg2
BuildRequires:  cpio
BuildRequires:  systemd-rpm-macros

Requires:       glibc
Requires:       libgcc
Requires:       alsa-lib
Requires:       curl
# Voxtype records through ALSA; on PipeWire that needs the ALSA plugin.
Requires:       pipewire-alsa
# The GGUF workers beside the Vulkan and ONNX binaries link libvulkan.so.1 and
# cannot start without the loader, even on the CPU (PKGBUILD depends_x86_64).
Requires:       vulkan-loader
Recommends:     wtype
Recommends:     wl-clipboard
Recommends:     libnotify
Recommends:     gtk4-layer-shell

%description
Voxtype is push-to-talk voice-to-text for Linux: hold a key, speak, and the
text is typed at the cursor. Fully offline transcription with Whisper or ONNX
engines; the /usr/bin/voxtype wrapper picks the binary that fits the CPU, and
"voxtype setup gpu --enable" switches to Vulkan.

%prep
%setup -q -c -T -n %{name}-%{version}
gpg --homedir "$PWD/.gnupg" --batch --quiet --import "%{SOURCE2}"
gpg --homedir "$PWD/.gnupg" --batch --verify "%{SOURCE1}" "%{SOURCE0}"
rpm2cpio "%{SOURCE0}" | cpio -idm --quiet
rm -rf usr/lib/.build-id
# The Settings plugin must be the one for this release, as the PKGBUILD checks.
plugin=usr/share/voxtype/omarchy-plugin/io.voxtype.settings
[ -f "$plugin/%{version}/Panel.qml" ] || exit 1
grep -q '"version"[[:space:]]*:[[:space:]]*"%{version}"' "$plugin/manifest.json" || exit 1

%build
# Nothing to build: Voxtype's release binaries.

%install
cp -a etc usr %{buildroot}/

%post
# As Voxtype's own package does: the wrapper's SELinux label.
restorecon %{_bindir}/voxtype 2>/dev/null || :

%files
%config(noreplace) %{_sysconfdir}/voxtype/config.toml
%dir %{_sysconfdir}/voxtype
%{_bindir}/voxtype
%{_bindir}/voxtype-audio-bridge
%{_bindir}/voxtype-osd
%{_bindir}/voxtype-configure-launcher
%{_prefix}/lib/voxtype
%{_userunitdir}/voxtype.service
%{_datadir}/voxtype
%{_datadir}/applications/voxtype-configure.desktop
%{_datadir}/applications/voxtype-meetings.desktop
%{_datadir}/icons/hicolor/*/apps/voxtype.*
%{_mandir}/man1/voxtype*.1*
%{_datadir}/bash-completion/completions/voxtype
%{_datadir}/zsh/site-functions/_voxtype
%{_datadir}/fish/vendor_completions.d/voxtype.fish
%{_docdir}/voxtype

%changelog
* Sun Dec 06 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.3.2-1
- Update to 1.3.2, following omarchy-pkgs.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.3.1-1
- Update to 1.3.1, following omarchy-pkgs: GGUF workers, the Omarchy Settings
  plugin, vulkan-loader required. The release RPM now ships the configure
  launcher and desktop entry itself.

* Tue Oct 13 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 1.1.0-2
- Package for Omadora from Voxtype's signed release RPM, mirroring omarchy-pkgs.
