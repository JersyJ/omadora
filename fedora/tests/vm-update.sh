#!/bin/bash

# Update a test VM installed from an earlier release with `omarchy update`, the
# way a person runs it (the password typed at its sudo prompt), and check the
# result: the omarchy packages moved to the current build, the update finished,
# no failed units, no SELinux denials. Use it on every sync: keep the VM of the
# previous sync and its snapshot.
#
# Needs a VM installed with OMADORA_VM_PASSWORD_LOGIN=1 (fedora/tests/vm-install.sh)
# and, by default, its "tested" snapshot (vm-install's state after the login
# test), which is restored first so the run always starts from the old release.
#
# Usage: fedora/tests/vm-update.sh <workdir> [snapshot]
#   OMADORA_VM_PASSWORD=<text>  the test user's password (default Kestrel-Window-2026,
#                               what the login test leaves)
#   OMADORA_VM_SB_VARS=<file>   boot with Secure Boot on (see vm-console.py)

set -euo pipefail
source "$(dirname "$(realpath "$0")")/../lib/common.sh"

work=$(realpath "${1:?usage: fedora/tests/vm-update.sh <workdir> [snapshot]}")
snapshot=${2:-tested}
password=${OMADORA_VM_PASSWORD:-Kestrel-Window-2026}
export OMADORA_VM_DIR=$work OMADORA_VM_LUKS=omadora-disk OMADORA_VM_PASSWORD=$password

qemu-img snapshot -a "$snapshot" "$work/disk.qcow2" || die "no snapshot '$snapshot' in $work/disk.qcow2"

session='export XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; eval "$(systemctl --user show-environment | grep -E "^(WAYLAND_DISPLAY|HYPRLAND_INSTANCE_SIGNATURE|PATH)=" | sed "s/^/export /")"'
# omarchy update revokes sudo's cached password and asks for it once on its own
# terminal: give it one (script) and type the password into it.
update="$session; (sleep 5; printf '%s\\n' '$password') | timeout 3000 script -qefc 'OMARCHY_UPDATE_UNATTENDED=1 omarchy update -y' ~/update.log >/dev/null; echo \"UPDATE exit=\$?\"; sed 's/\\x1b\\[[0-9;?]*[a-zA-Z]//g' ~/update.log | tr -d '\\r' | grep -E 'Running migration|Reboot\\?|Something went wrong|Error|error:' | tail -20"
after="echo \"BEFORE \$(cat ~/before-version)\"; echo \"AFTER \$(rpm -q --qf '%{VERSION}-%{RELEASE}' omarchy)\"; echo \"FAILED_UNITS \$(systemctl --failed --no-legend | wc -l)\"; systemctl --failed --no-legend --plain | sed \"s/^/FAILED_UNIT /\"; for u in \$(systemctl --failed --no-legend --plain | cut -d\" \" -f1); do journalctl -b -u \"\$u\" -o cat -n 8 --no-pager | sed \"s/^/ERR \$u: /\"; done; echo \"AVC \$(printf '%s\\n' '$password' | sudo -S -p '' ausearch -m avc -ts boot 2>/dev/null | grep -c type=AVC)\"; echo \"USER_AVC \$(printf '%s\\n' '$password' | sudo -S -p '' ausearch -m user_avc -ts boot 2>/dev/null | grep -c denied)\""

OMADORA_VM_COMMAND_TIMEOUT=3600 "$FEDORA_DIR/tests/vm-console.py" --login \
  "rpm -q --qf '%{VERSION}-%{RELEASE}' omarchy >~/before-version; cat ~/before-version" \
  "$update" "$after" | tee "$work/update.log" | grep -aoE '(UPDATE|BEFORE|AFTER|FAILED_UNITS|FAILED_UNIT|ERR|AVC|USER_AVC) .*|Running migration.*|Linux kernel.*|Something went wrong.*' || true

# Terminal replies can precede a marker on its line, so markers match anywhere.
grep -aq 'UPDATE exit=0' "$work/update.log" || die "omarchy update failed; see $work/update.log"
before=$(grep -aoE 'BEFORE [^ ]+' "$work/update.log" | tail -1 | cut -d' ' -f2)
after=$(grep -aoE 'AFTER [^ ]+' "$work/update.log" | tail -1 | cut -d' ' -f2)
[[ -n $after && $after != "$before" ]] || die "omarchy did not move from $before"
# Failed units and denials are collected, not fatal here, so the reboot below
# still runs: a unit that failed during the update may recover at boot.
failures=()
grep -aqE 'FAILED_UNITS 0$' "$work/update.log" || failures+=("units failed after the update; see $work/update.log")
grep -aqE '(^|[^_])AVC 0$' "$work/update.log" || failures+=("SELinux denials after the update; see $work/update.log")
# systemd's own SELinux checks (USER_AVC) can deny a package scriptlet while
# selinux-policy reloads in the same transaction (seen: moby-engine's
# mark-restart against selinux-policy 45.21, "Failed to set unit properties on
# docker.service: Access denied"). That is Fedora's, and transient: report it.
grep -aqE 'USER_AVC 0$' "$work/update.log" || warn "systemd SELinux denials (USER_AVC) during the update; see ausearch -m user_avc in the VM"
if (( ${#failures[@]} == 0 )); then
  info "omarchy update: $before -> $after, no failed units, no SELinux denials"
else
  warn "omarchy update: $before -> $after, but: ${failures[*]}"
fi

# Some changes take effect only at the next boot (4.6.0 moves the login screen
# from SDDM to greetd). The VM's test watcher, from the kickstart it was
# installed with, may know only the old login screen: give it one that knows
# both, then reboot, log in with the password and check the new session.
watcher=$(base64 -w0 <<'SCRIPT'
#!/bin/bash
until pgrep -u greetd -f 'ui/greeter\.qml' >/dev/null || pgrep -f sddm-greeter >/dev/null; do sleep 2; done
echo "=== OMADORA GREETER" >/dev/ttyS0
until loginctl list-sessions --no-legend | awk -v u="$(id -un 1000)" '$3 == u && $4 == "seat0"' | grep -q .; do sleep 2; done
echo "=== OMADORA SESSION" >/dev/ttyS0
SCRIPT
)
"$FEDORA_DIR/tests/vm-console.py" "echo $watcher | base64 -d >/tmp/watch; printf '%s\\n' '$password' | sudo -S -p '' install -m 0755 /tmp/watch /usr/local/sbin/omadora-test-watch; echo WATCHER \$?" | grep -aq 'WATCHER 0' || die "could not update the VM's test watcher"

reboot_check="$session; echo \"DM \$(readlink -f /etc/systemd/system/display-manager.service)\"; s=\$(loginctl list-sessions --no-legend | awk -v u=\$(id -un) '\$3 == u && \$4 == \"seat0\" { print \$1; exit }'); echo \"SESSION \$(loginctl show-session \$s -p Type -p Desktop -p Service --value | paste -sd' ')\"; echo \"KEYRING_LOCKED \$(busctl --user get-property org.freedesktop.secrets /org/freedesktop/secrets/collection/login org.freedesktop.Secret.Collection Locked 2>&1)\"; echo \"FAILED_UNITS \$(systemctl --failed --no-legend | wc -l)\"; systemctl --failed --no-legend --plain | sed \"s/^/FAILED_UNIT /\"; echo \"AVC \$(printf '%s\\n' '$password' | sudo -S -p '' ausearch -m avc -ts boot 2>/dev/null | grep -c type=AVC)\"; echo \"SD_AVC \$(printf '%s\\n' '$password' | sudo -S -p '' journalctl -b -q -o cat _COMM=systemd --grep 'avc:  denied' | wc -l)\"; printf '%s\\n' '$password' | sudo -S -p '' journalctl -b -q -o cat _COMM=systemd --grep 'avc:  denied' | sed 's/^/SD_DENIED /'"
"$FEDORA_DIR/tests/vm-console.py" --login "$reboot_check" | tee "$work/update-reboot.log" | grep -aoE '(DM|SESSION|KEYRING_LOCKED|FAILED_UNITS|FAILED_UNIT|AVC|SD_AVC|SD_DENIED) .*' || true
grep -aE '^SESSION ' "$work/update-reboot.log" | grep -aw wayland | grep -aqw Hyprland || die "no Hyprland session after the reboot; see $work/update-reboot.log"
grep -aqE 'KEYRING_LOCKED b false' "$work/update-reboot.log" || die "the login keyring stayed locked after the reboot; see $work/update-reboot.log"
grep -aqE 'FAILED_UNITS 0$' "$work/update-reboot.log" || die "units failed after the reboot; see $work/update-reboot.log"
grep -aqE '(^|[^_])AVC 0$' "$work/update-reboot.log" || die "SELinux denials after the reboot; see $work/update-reboot.log"
# A user's systemd checks SELinux itself but cannot write to the audit log, so
# what it denies (the login screen asking the greetd user's systemd to start a
# unit) is only in the journal.
grep -aqE 'SD_AVC 0$' "$work/update-reboot.log" || die "systemd SELinux denials after the reboot (SD_DENIED in $work/update-reboot.log)"
info "after the reboot: $(grep -aoE 'DM [^ ]+' "$work/update-reboot.log" | tail -1 | cut -d' ' -f2), password login, keyring unlocked, no failed units, no SELinux denials"
(( ${#failures[@]} == 0 )) || die "${failures[*]}"
