# Seed the first run of Chrome and Chromium: follow system appearance ("device")
# instead of dark, and skip the terms-of-service dialog Chromium 151 turned on by
# default. Each reads initial_preferences from beside its own binary.
# Fedora fork: Chrome's vendor RPM installs to /opt/google/chrome as on Arch and
# ships no preferences file there. Fedora's Chromium reads its initial
# preferences from /etc/chromium/master_preferences (Arch:
# /usr/lib/chromium/initial_preferences).
for prefs_file in /opt/google/chrome/initial_preferences /etc/chromium/master_preferences; do
  mkdir -p "$(dirname "$prefs_file")"
  echo '{"distribution":{"require_eula":false},"browser":{"theme":{"color_scheme":0,"color_scheme2":0}}}' > \
    "$prefs_file"
done
