# sherpa-onnx for Orbylis Desktop: the wake word ("Hey Orby"), voice detection and speech output of the Orby assistant,
# on Fedora's ONNX Runtime. Fedora does not ship it. The C API (libsherpa-onnx-c-api) is what Orby calls.
#
# Its build fetches pinned third-party sources; they are all listed below (the URLs and hashes are the ones in its
# cmake/*.cmake) and put where cmake looks first, so the build needs no network.
#
# Since 2.0 sherpa-onnx has no phonemizer of its own: a voice needs a lexicon, or the caller passes phonemes
# (espeak-ng --ipa) as tokens.

Summary:        Speech recognition, keyword spotting and speech synthesis on ONNX Runtime
Name:           sherpa-onnx
Version:        2.0.4
Release:        1.orbylis1%{?dist}

License:        Apache-2.0 AND BSD-3-Clause AND MIT AND MPL-2.0
URL:            https://github.com/k2-fsa/sherpa-onnx
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/sherpa-onnx-%{version}.tar.gz
Source1:        https://github.com/csukuangfj/kaldi-native-fbank/archive/refs/tags/v1.23.3.tar.gz#/kaldi-native-fbank-1.23.3.tar.gz
Source2:        https://github.com/csukuangfj/openfst/archive/refs/tags/v1.8.5-2026-11-21.tar.gz#/openfst-1.8.5-2026-11-21.tar.gz
Source3:        https://github.com/mborgerding/kissfft/archive/febd4caeed32e33ad8b2e0bb5ea77542c40f18ec.zip#/kissfft-febd4caeed32e33ad8b2e0bb5ea77542c40f18ec.zip
Source4:        https://github.com/JuliaStrings/utf8proc/archive/refs/tags/v2.12.0.tar.gz#/utf8proc-2.12.0.tar.gz
Source5:        https://github.com/k2-fsa/kaldifst/archive/refs/tags/v1.9.2.tar.gz#/kaldifst-1.9.2.tar.gz
Source6:        https://github.com/k2-fsa/kaldi-decoder/archive/refs/tags/v0.6.5.tar.gz#/kaldi-decoder-0.6.5.tar.gz
Source7:        https://gitlab.com/libeigen/eigen/-/archive/5.0.1/eigen-5.0.1.tar.gz
Source8:        https://github.com/pkufool/simple-sentencepiece/archive/refs/tags/v0.7.tar.gz#/simple-sentencepiece-0.7.tar.gz
Source9:        https://github.com/nlohmann/json/archive/refs/tags/v3.12.0.tar.gz#/json-3.12.0.tar.gz

ExclusiveArch:  x86_64 aarch64

BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  onnxruntime-devel
BuildRequires:  chrpath

Provides:       bundled(kaldi-native-fbank) = 1.23.3
Provides:       bundled(openfst) = 1.8.5
Provides:       bundled(kissfft)
Provides:       bundled(utf8proc) = 2.12.0
Provides:       bundled(kaldifst) = 1.9.2
Provides:       bundled(kaldi-decoder) = 0.6.5
Provides:       bundled(eigen3) = 5.0.1
Provides:       bundled(simple-sentencepiece) = 0.7
Provides:       bundled(json) = 3.12.0

%description
sherpa-onnx runs speech models on this computer with ONNX Runtime: keyword
spotting, voice activity detection, recognition and synthesis.

%package devel
Summary:        Development files for sherpa-onnx
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
The header of the sherpa-onnx C API and the library links to build against it.

%package tools
Summary:        Command line tools of sherpa-onnx
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description tools
Programs that run a sherpa-onnx model on a sound file, for testing.

%prep
%autosetup -p1
cp %{SOURCE1} %{SOURCE2} %{SOURCE3} %{SOURCE4} %{SOURCE5} %{SOURCE6} %{SOURCE7} %{SOURCE8} %{SOURCE9} .

%build
export SHERPA_ONNXRUNTIME_INCLUDE_DIR=%{_includedir}/onnxruntime
export SHERPA_ONNXRUNTIME_LIB_DIR=%{_libdir}
%cmake -GNinja \
    -DBUILD_SHARED_LIBS=ON \
    -DSHERPA_ONNX_ENABLE_C_API=ON \
    -DSHERPA_ONNX_ENABLE_TTS=ON \
    -DSHERPA_ONNX_ENABLE_BINARY=ON \
    -DSHERPA_ONNX_ENABLE_PYTHON=OFF \
    -DSHERPA_ONNX_ENABLE_TESTS=OFF \
    -DSHERPA_ONNX_ENABLE_PORTAUDIO=OFF \
    -DSHERPA_ONNX_ENABLE_WEBSOCKET=OFF \
    -DSHERPA_ONNX_ENABLE_SPEAKER_DIARIZATION=OFF \
    -DSHERPA_ONNX_BUILD_C_API_EXAMPLES=OFF \
    -DSHERPA_ONNX_LINK_LIBSTDCPP_STATICALLY=OFF
%cmake_build

%install
%cmake_install
# Upstream installs into lib on every platform, with a copy of ONNX Runtime (Fedora's own is used) and a stray .pc
rm %{buildroot}%{_prefix}/lib/libonnxruntime* %{buildroot}%{_prefix}/sherpa-onnx.pc
mkdir -p %{buildroot}%{_libdir}
mv %{buildroot}%{_prefix}/lib/libsherpa-onnx-*.so %{buildroot}%{_libdir}/
# Run paths meant for its Python wheel, which Fedora refuses
chrpath --delete %{buildroot}%{_bindir}/sherpa-onnx* %{buildroot}%{_libdir}/libsherpa-onnx-*.so

%check
test -e %{buildroot}%{_includedir}/sherpa-onnx/c-api/c-api.h
LD_LIBRARY_PATH=%{buildroot}%{_libdir} %{buildroot}%{_bindir}/sherpa-onnx-keyword-spotter --help >/dev/null 2>&1 || test $? -le 1

%files
%license LICENSE
%doc README.md
# Unversioned upstream: the soname is the file name
%{_libdir}/libsherpa-onnx-c-api.so
%{_libdir}/libsherpa-onnx-cxx-api.so

%files devel
%{_includedir}/sherpa-onnx/

%files tools
%{_bindir}/sherpa-onnx*

%changelog
* Thu Dec 31 2026 Orbylis Desktop <packaging@orbylis.org> - 2.0.4-1.orbylis1
- First package
