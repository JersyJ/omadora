# Mirrors omacom/omarchy-pkgs pkgbuilds/maplemono-nf-cn-basic (7.9-1): the four
# styles a terminal uses, a quarter of the full family's sixteen.

Name:           maplemono-nf-cn-basic
Version:        7.9
Release:        1%{?dist}
Summary:        Maple Mono Nerd Font with Chinese glyphs: regular, bold and their italics
License:        OFL-1.1
URL:            https://github.com/subframe7536/maple-font
Source0:        %{url}/releases/download/v%{version}/MapleMono-NF-CN.zip#/MapleMono-NF-CN-%{version}.zip
BuildArch:      noarch
BuildRequires:  unzip
Requires:       fontconfig
Provides:       ttf-font-nerd

%description
Regular, Bold, Italic and Bold Italic faces of Maple Mono NF CN (hinted), a
monospaced font with Nerd Font icons and Chinese glyphs.

%prep
%setup -q -c -T
unzip -q %{SOURCE0} MapleMono-NF-CN-Regular.ttf MapleMono-NF-CN-Bold.ttf MapleMono-NF-CN-Italic.ttf MapleMono-NF-CN-BoldItalic.ttf LICENSE.txt

%build

%install
install -d %{buildroot}%{_datadir}/fonts/%{name}
install -m 0644 MapleMono-NF-CN-{Regular,Bold,Italic,BoldItalic}.ttf %{buildroot}%{_datadir}/fonts/%{name}/

%files
%license LICENSE.txt
%{_datadir}/fonts/%{name}

%changelog
* Sun Dec 27 2026 Dominik Lichnovsky <dlichnovsky1@gmail.com> - 7.9-1
- Package for Omadora, mirroring omarchy-pkgs.
