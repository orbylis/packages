# Written after rust2rpm; needed by gstreamer1-plugin-rsrtp and not in Fedora
# Tests off: they need dev-dependencies that nothing else here uses
%bcond check 0
%global debug_package %{nil}

%global crate rtp-types

Name:           rust-rtp-types
Version:        0.1.2
Release:        1.orbylis1%{?dist}
Summary:        RTP parsing and writing

License:        MIT OR Apache-2.0
URL:            https://crates.io/crates/rtp-types
Source:         %{crates_source}

BuildRequires:  cargo-rpm-macros >= 24
# Also listed statically: `dnf builddep` in scripts/local-build.sh does not run %generate_buildrequires.
BuildRequires:  (crate(smallvec) >= 1.0.0 with crate(smallvec) < 2.0.0~)
BuildRequires:  (crate(thiserror) >= 1.0.0 with crate(thiserror) < 2.0.0~)
BuildRequires:  (crate(smallvec/default) >= 1.0.0 with crate(smallvec/default) < 2.0.0~)
BuildRequires:  (crate(smallvec/union) >= 1.0.0 with crate(smallvec/union) < 2.0.0~)
BuildRequires:  (crate(thiserror/default) >= 1.0.0 with crate(thiserror/default) < 2.0.0~)

%global _description %{expand:
RTP parsing and writing.}

%description %{_description}

%package        devel
Summary:        %{summary}
BuildArch:      noarch

%description    devel %{_description}

This package contains library source intended for building other packages which
use the "%{crate}" crate.

%files          devel
%license %{crate_instdir}/LICENSE-APACHE
%license %{crate_instdir}/LICENSE-MIT
%doc %{crate_instdir}/README.md
%{crate_instdir}/

%package     -n %{name}+default-devel
Summary:        %{summary}
BuildArch:      noarch

%description -n %{name}+default-devel %{_description}

This package contains library source intended for building other packages which
use the "default" feature of the "%{crate}" crate.

%files       -n %{name}+default-devel
%ghost %{crate_instdir}/Cargo.toml

%prep
%autosetup -n %{crate}-%{version} -p1
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires

%build
%cargo_build

%install
%cargo_install

%if %{with check}
%check
%cargo_test
%endif

%changelog
* Thu Dec 31 2026 Orbylis Desktop <noreply@orbylis-desktop.invalid> - 0.1.2-1.orbylis1
- Initial package
