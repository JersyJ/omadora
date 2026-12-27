# Mirrors omacom/omarchy-pkgs pkgbuilds/playwright-cli (0.1.27-1).
# Microsoft publishes playwright-cli only to npm. The build installs the
# pinned tarball with npm, which fetches its exact Playwright dependencies from
# the registry, so the COPR build needs network access. Plain JavaScript, so
# noarch. It drives the installed Chrome or Chromium rather than a browser
# Playwright downloads.

Name:           playwright-cli
Version:        0.1.27
Release:        1%{?dist}
Summary:        Browser automation CLI for coding agents, from Microsoft's Playwright
License:        Apache-2.0
URL:            https://github.com/microsoft/playwright-cli
Source0:        https://registry.npmjs.org/@playwright/cli/-/cli-%{version}.tgz#/%{name}-%{version}.tgz
BuildArch:      noarch

BuildRequires:  nodejs
BuildRequires:  npm
Requires:       nodejs
# Omadora's /usr/bin/chromium (from omarchy-settings) is the fallback browser.
Suggests:       chromium

%description
Playwright CLI is a browser automation command line for coding agents, from
Microsoft's Playwright. It drives Google Chrome, or Chromium at
/usr/bin/chromium when Chrome is not installed.

%prep
# npm installs the tarball as it is.

%build

%install
# --ignore-scripts keeps Playwright from downloading browsers.
npm install --global --ignore-scripts --omit=dev --no-audit --no-fund \
  --cache "$PWD/npm-cache" --prefix %{buildroot}%{_prefix} "%{SOURCE0}"

mod=%{buildroot}%{_prefix}/lib/node_modules/@playwright/cli
core=$mod/node_modules/playwright-core

# With no browser chosen by --browser, a config file or the environment,
# Playwright runs Chrome from /opt/google/chrome. Where only Chromium is
# installed, run that instead of failing on the missing Chrome.
default='browser.launchOptions.channel = "chrome";'
chromium='if (browser.launchOptions.executablePath === void 0 \&\& !require("fs").existsSync("/opt/google/chrome/chrome") \&\& require("fs").existsSync("/usr/bin/chromium")) browser.launchOptions.executablePath = "/usr/bin/chromium"; else '
# grep -o counts matches, not lines: the bundle may put several on one line.
if (( $(grep -oF "$default" "$core/lib/coreBundle.js" | wc -l) != 1 )); then
  echo "Expected one default Chrome channel in playwright-core's coreBundle.js" >&2
  exit 1
fi
sed -i "s|${default}|${chromium}${default}|" "$core/lib/coreBundle.js"
if (( $(grep -oF 'executablePath = "/usr/bin/chromium"' "$core/lib/coreBundle.js" | wc -l) != 1 )); then
  echo "The Chromium fallback did not land in playwright-core's coreBundle.js" >&2
  exit 1
fi

# dnf updates this install, so the daily npm check for a newer release would
# only point at an `npm install -g` that cannot replace it.
rm %{buildroot}%{_bindir}/%{name}
cat >%{buildroot}%{_bindir}/%{name} <<'WRAPPER'
#!/bin/sh
export NO_UPDATE_NOTIFIER=1
exec /usr/lib/node_modules/@playwright/cli/playwright-cli.js "$@"
WRAPPER
chmod 0755 %{buildroot}%{_bindir}/%{name}

install -D -m 0644 -t %{buildroot}%{_licensedir}/%{name} \
  "$mod/LICENSE" "$core/NOTICE" "$core/ThirdPartyNotices.txt"

%check
mod=%{buildroot}%{_prefix}/lib/node_modules/@playwright/cli
# A sed that breaks the bundle fails here, whatever --help loads.
node --check "$mod/node_modules/playwright-core/lib/coreBundle.js"
HOME="$PWD/check-home" NO_UPDATE_NOTIFIER=1 node "$mod/playwright-cli.js" --help

%files
%license %{_licensedir}/%{name}/LICENSE
%license %{_licensedir}/%{name}/NOTICE
%license %{_licensedir}/%{name}/ThirdPartyNotices.txt
%{_bindir}/%{name}
# Shared with any other @playwright package; Node.js (nodejs22) owns node_modules.
%dir %{_prefix}/lib/node_modules/@playwright
%{_prefix}/lib/node_modules/@playwright/cli

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.1.27-1
- Update to 0.1.27, following omarchy-pkgs 469d9e8d.

* Sat Nov 28 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 0.1.25-1
- Package for Omadora, mirroring omarchy-pkgs.
