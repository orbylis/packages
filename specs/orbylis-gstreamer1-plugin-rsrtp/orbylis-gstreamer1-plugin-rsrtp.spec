# The RTP payloaders and depayloaders of gst-plugins-rs, which Fedora does not package. Remote Control sends AV1 with
# rtpav1pay, and Porthole receives it with rtpav1depay.
%global crate gst-plugin-rtp

Name:           gstreamer1-plugin-rsrtp
Version:        0.15.4
Release:        1.orbylis1%{?dist}
Summary:        GStreamer RTP elements written in Rust, AV1 among them

License:        MPL-2.0
URL:            https://gitlab.freedesktop.org/gstreamer/gst-plugins-rs
Source:         %{crates_source}

BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  python3
BuildRequires:  pkgconfig(gstreamer-1.0)
BuildRequires:  pkgconfig(gstreamer-audio-1.0)
BuildRequires:  pkgconfig(gstreamer-base-1.0)
BuildRequires:  pkgconfig(gstreamer-net-1.0)
BuildRequires:  pkgconfig(gstreamer-rtp-1.0)
BuildRequires:  pkgconfig(gstreamer-video-1.0)
# Also listed statically: `dnf builddep` in scripts/local-build.sh does not run %generate_buildrequires.
BuildRequires:  (crate(anyhow/default) >= 1 with crate(anyhow/default) < 2~)
BuildRequires:  (crate(atomic_refcell/default) >= 0.1 with crate(atomic_refcell/default) < 0.2~)
BuildRequires:  (crate(bitstream-io/default) >= 4 with crate(bitstream-io/default) < 5~)
BuildRequires:  (crate(byte-slice-cast/default) >= 1.2 with crate(byte-slice-cast/default) < 2~)
BuildRequires:  (crate(chrono/default) >= 0.4 with crate(chrono/default) < 0.5~)
BuildRequires:  (crate(futures/default) >= 0.3 with crate(futures/default) < 0.4~)
BuildRequires:  (crate(gio/default) >= 0.22.0 with crate(gio/default) < 0.23.0~)
BuildRequires:  (crate(glib/default) >= 0.22.0 with crate(glib/default) < 0.23.0~)
BuildRequires:  (crate(gstreamer/default) >= 0.25.0 with crate(gstreamer/default) < 0.26.0~)
BuildRequires:  (crate(gstreamer-audio/default) >= 0.25.0 with crate(gstreamer-audio/default) < 0.26.0~)
BuildRequires:  (crate(gstreamer-base/default) >= 0.25.0 with crate(gstreamer-base/default) < 0.26.0~)
BuildRequires:  (crate(gstreamer-net/default) >= 0.25.0 with crate(gstreamer-net/default) < 0.26.0~)
BuildRequires:  (crate(gstreamer-rtp/default) >= 0.25.0 with crate(gstreamer-rtp/default) < 0.26.0~)
BuildRequires:  (crate(gstreamer-video/default) >= 0.25.0 with crate(gstreamer-video/default) < 0.26.0~)
BuildRequires:  (crate(hex/default) >= 0.4.3 with crate(hex/default) < 0.5.0~)
BuildRequires:  (crate(log/default) >= 0.4 with crate(log/default) < 0.5~)
BuildRequires:  (crate(lru/default) >= 0.18 with crate(lru/default) < 0.19~)
BuildRequires:  (crate(rand/default) >= 0.10 with crate(rand/default) < 0.11~)
BuildRequires:  (crate(rtcp-types/default) >= 0.3 with crate(rtcp-types/default) < 0.4~)
BuildRequires:  (crate(rtp-types/default) >= 0.1 with crate(rtp-types/default) < 0.2~)
BuildRequires:  (crate(slab/default) >= 0.4.9 with crate(slab/default) < 0.5.0~)
BuildRequires:  (crate(smallvec/default) >= 1.11 with crate(smallvec/default) < 2.0~)
BuildRequires:  (crate(thiserror/default) >= 2.0 with crate(thiserror/default) < 3.0~)
BuildRequires:  (crate(time/default) >= 0.3 with crate(time/default) < 0.4~)
BuildRequires:  (crate(tokio/default) >= 1.0 with crate(tokio/default) < 2.0~)
BuildRequires:  (crate(tokio-util/default) >= 0.7.15 with crate(tokio-util/default) < 0.8.0~)
BuildRequires:  (crate(gst-plugin-version-helper/default) >= 0.8 with crate(gst-plugin-version-helper/default) < 0.9~)
BuildRequires:  (crate(gstreamer/v1_20) >= 0.25.0 with crate(gstreamer/v1_20) < 0.26.0~)
BuildRequires:  (crate(gstreamer-audio/v1_20) >= 0.25.0 with crate(gstreamer-audio/v1_20) < 0.26.0~)
BuildRequires:  (crate(gstreamer-base/v1_20) >= 0.25.0 with crate(gstreamer-base/v1_20) < 0.26.0~)
BuildRequires:  (crate(gstreamer-net/v1_20) >= 0.25.0 with crate(gstreamer-net/v1_20) < 0.26.0~)
BuildRequires:  (crate(gstreamer-rtp/v1_20) >= 0.25.0 with crate(gstreamer-rtp/v1_20) < 0.26.0~)
BuildRequires:  (crate(gstreamer-video/v1_20) >= 0.25.0 with crate(gstreamer-video/v1_20) < 0.26.0~)
BuildRequires:  (crate(smallvec/union) >= 1.11 with crate(smallvec/union) < 2.0~)
BuildRequires:  (crate(smallvec/write) >= 1.11 with crate(smallvec/write) < 2.0~)
BuildRequires:  (crate(smallvec/const_generics) >= 1.11 with crate(smallvec/const_generics) < 2.0~)
BuildRequires:  (crate(smallvec/const_new) >= 1.11 with crate(smallvec/const_new) < 2.0~)
BuildRequires:  (crate(time/std) >= 0.3 with crate(time/std) < 0.4~)
BuildRequires:  (crate(tokio/rt-multi-thread) >= 1.0 with crate(tokio/rt-multi-thread) < 2.0~)
BuildRequires:  (crate(tokio/time) >= 1.0 with crate(tokio/time) < 2.0~)
BuildRequires:  (crate(tokio/sync) >= 1.0 with crate(tokio/sync) < 2.0~)

%description
%{summary}.

%prep
%autosetup -n %{crate}-%{version} -p1
# Tests and examples are not built, and what only they need is not asked for
python3 - <<'PY'
import re
text = open("Cargo.toml").read()
text = re.sub(r"(?ms)^\[(\[(example|test)\]|dev-dependencies[^\]]*)\]\n.*?(?=^\[|\Z)", "", text)
open("Cargo.toml", "w").write(text)
PY
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires

%build
%cargo_build

%install
install -Dm755 target/rpm/libgstrsrtp.so %{buildroot}%{_libdir}/gstreamer-1.0/libgstrsrtp.so

%files
%license LICENSE-MPL-2.0
%{_libdir}/gstreamer-1.0/libgstrsrtp.so

%changelog
* Thu Dec 31 2026 Orbylis Desktop <noreply@orbylis-desktop.invalid> - 0.15.4-1.orbylis1
- Initial package: AV1 for Remote Control
