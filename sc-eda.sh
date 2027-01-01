#!/usr/bin/env bash
# Silicon Craft VLSI | Silicic Innova Technologies Pvt Ltd, Chennai
# Dr. K. Swaminathan | Open-source EDA installer
# Builds run as the invoking user. Only the Ubuntu package transaction uses sudo.
set -Eeuo pipefail
umask 022

version=3.2.0
die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
note() { printf '\n==> %s\n' "$*"; }
usage() {
    printf 'Silicon Craft VLSI | Silicic Innova Technologies Pvt Ltd, Chennai\n'
    printf 'Dr. K. Swaminathan • EDA installer %s • Ubuntu 24.04 x86-64\n' "$version"
    cat <<'HELP'
Usage: bash sc-eda.sh [groups...] [options]
  --native     Digital, analog, physical, timing, RISC-V, SKY130 and ASAP7 (default)
  --all        Native suite plus the OpenLane 2 container
  --digital    Icarus, Verilator, GTKWave, Yosys, ABC, SymbiYosys and solvers
  --analog     Magic, Netgen LVS, Ngspice, Xschem, KLayout and SKY130
  --physical   OpenROAD, its embedded STA, ORFS, digital tools and both platforms
  --timing     Standalone OpenSTA, CUDD and OpenTimer
  --riscv      Bare-metal RISC-V compiler and binutils
  --sky130     SKY130A/B Open_PDKs, primitives, I/O and HD standard cells
  --asap7      Predictive ASAP7 r1p7 PDK and ORFS 7.5-track digital platform
  --openlane   OpenLane 2, Podman, SKY130, Icarus, KLayout and lab prerequisites
Options:
  --dry-run    Print plan and dependencies only. No writes, sudo or downloads.
  --check-deps Check Ubuntu package status only. No writes, sudo or downloads.
  --deps-only  Install Ubuntu dependencies only, including build prerequisites.
  --no-apt     Require all Ubuntu prerequisites to be installed already.
  --verify     Recheck an installed selection without sudo or downloads.
  --prefix DIR Private installation root (default ~/.local/share/silicon-craft-eda)
  --cache DIR  Reuse downloaded archives after checking their hashes.
  --jobs N     Build parallelism (default capped using RAM and CPUs).
  --version    Print the installer version.
  --help       Show this help.
Groups can be combined. Use the same groups with --verify.
ASAP7 is predictive and for education/research. No commercial 7 nm process is supplied.
HELP
}

declare -A selected=()
select_group() {
    local name=$1
    [[ ! -v selected[$name] ]] || return 0
    selected[$name]=1
    case $name in
        all) select_group native; select_group openlane ;;
        native) for name in analog physical timing riscv; do select_group "$name"; done ;;
        analog|openlane) select_group sky130 ;;
        physical) select_group digital; select_group sky130; select_group asap7 ;;
        asap7) select_group orfs ;;
    esac
}
has() { [[ -v selected[$1] ]]; }

root=$HOME/.local/share/silicon-craft-eda
cache=
dry=0 verify=0 deps_only=0 check_deps=0 no_apt=0
parse_options() {
    local ram_jobs
    jobs=$(nproc)
    (( jobs <= 4 )) || jobs=4
    ram_jobs=$(awk '/^MemAvailable:/ {print int($2/2097152)}' /proc/meminfo)
    (( jobs <= ram_jobs )) || jobs=$ram_jobs
    (( jobs > 0 )) || jobs=1
    while (( $# )); do
        case $1 in
            --all|--native|--digital|--analog|--physical|--timing|--riscv|--sky130|--asap7|--openlane)
                select_group "${1#--}" ;;
            --help|-h) usage; exit 0 ;;
            --version) printf '%s\n' "$version"; exit 0 ;;
            --dry-run) dry=1 ;;
            --check-deps) check_deps=1 ;;
            --verify) verify=1 ;;
            --no-apt) no_apt=1 ;;
            --deps-only) deps_only=1 ;;
            --jobs|--prefix|--cache)
                [[ $# -ge 2 && -n $2 && $2 != -* ]] || die "Missing value for $1"
                case $1 in
                    --jobs) jobs=$2 ;;
                    --prefix) root=$2 ;;
                    --cache) cache=$2 ;;
                esac
                shift ;;
            *) die "Unknown argument $1. Use --help." ;;
        esac
        shift
    done
    (( ${#selected[@]} )) || select_group native
    [[ $jobs =~ ^[1-9][0-9]{0,2}$ ]] || die '--jobs must be a positive integer (1–999).'
    (( !deps_only || (!no_apt && !verify) )) || die '--deps-only conflicts with --no-apt and --verify.'
    (( !check_deps || (!deps_only && !verify && !no_apt) )) ||
        die '--check-deps is a standalone check. Combine it only with groups and planning options.'
    root=$(realpath -m -- "$root")
    cache=$(realpath -m -- "${cache:-$root/cache}")
    [[ $root =~ ^/[a-zA-Z0-9_./+-]+$ && $root != "$HOME" ]] || die 'Use a dedicated prefix without spaces or special characters.'
    [[ $cache != / && $cache != "$root" && $cache != "$HOME" ]] || die 'Use a dedicated archive directory.'
}

# Ubuntu installs transitive library dependencies through APT. Keep explicit
# headers and runtime programs here, even when the development host has them.
resolve_packages() {
    packages=(ca-certificates curl tar gzip coreutils findutils util-linux)
    if has digital; then
        packages+=(build-essential python3 iverilog verilator gtkwave klayout graphviz xdot
                   z3 libstdc++6 libatomic1 perl make pkg-config)
    fi
    if has sky130; then packages+=(zstd); fi
    if has orfs; then packages+=(git); fi
    if has analog; then
        packages+=(build-essential m4 autoconf automake libtool flex bison gawk
                   git tcl tcl-dev tk tk-dev tcllib tcsh libcairo2-dev libx11-dev
                   libxpm-dev libxaw7-dev libxrender-dev libxext-dev libxft-dev libxt-dev
                   libfontconfig1-dev libreadline-dev libncurses-dev libglu1-mesa-dev
                   freeglut3-dev mesa-common-dev libgl-dev libjpeg-dev libpng-dev zlib1g-dev
                   pkg-config python3 python3-tk xterm ngspice klayout irsim)
    fi
    if has physical; then
        packages+=(make time git tcl tcllib python3 python3-venv python3-dev python3-pip
                   unzip jq gawk bc ruby klayout rsync file patch libx11-xcb1 libx11-6
                   libsm6 libice6 libxcb-cursor0 libxcb-icccm4 libxcb-image0
                   libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 libxcb-shape0
                   libxcb-sync1 libxcb-xfixes0 libxcb-xkb1 libdbus-1-3 libfontconfig1
                   libxkbcommon-x11-0 libgl1 libegl1 libgl1-mesa-dri fonts-dejavu-core)
    fi
    if has timing; then
        packages+=(build-essential git cmake pkg-config bison flex swig zlib1g-dev
                   tcl tcl-dev libeigen3-dev libreadline-dev autoconf automake libtool
                   libboost-dev libfmt-dev libfl-dev)
    fi
    if has riscv; then packages+=(gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf); fi
    if has openlane; then packages+=(podman uidmap slirp4netns fuse-overlayfs passt make python3 iverilog klayout); fi
    mapfile -t packages < <(printf '%s\n' "${packages[@]}" | LC_ALL=C sort -u)
}

print_plan() {
    printf 'Silicon Craft VLSI | Silicic Innova Technologies Pvt Ltd, Chennai\nDr. K. Swaminathan | EDA installer %s\n' "$version"
    printf 'Components: %s\nPrefix: %s\nCache: %s\nBuild jobs: %s\n' "${!selected[*]}" "$root" "$cache" "$jobs"
    printf 'Ubuntu dependencies (%s): %s\n' "${#packages[@]}" "${packages[*]}"
    if has asap7; then echo 'ASAP7 r1p7 is a predictive 7 nm academic kit for education and research.'; fi
    if (( check_deps )); then echo 'Checking Ubuntu package status only. No package installs or downloads.'
    elif (( verify )); then echo 'Verification only. No package installs or downloads.'
    elif (( no_apt )); then echo 'APT disabled. Checking prerequisites before installation.'
    else echo 'APT will refresh package indexes and install the listed packages and their dependencies.'
    fi
    if (( deps_only )); then echo 'Ubuntu dependencies only.'; fi
}

check_host() {
    (( check_deps || EUID != 0 )) || die 'Run as your regular user. The installer uses sudo only for APT.'
    [[ $(uname -m) == x86_64 && -r /etc/os-release ]] || die 'Requires Ubuntu 24.04 x86-64.'
    # shellcheck disable=SC1091
    . /etc/os-release
    [[ $ID == ubuntu && $VERSION_ID == 24.04 ]] || die 'Supported host: Ubuntu 24.04 (including WSL2 and VMs).'
}

installed() {
    local label
    for label in "$@"; do
        printf 'The tool %s installed successfully\n' "$label"
    done
}

package_present() {
    [[ $(dpkg-query -W -f='${db:Status-Status}' "$1" 2>/dev/null) == installed ]]
}

install_deps() {
    local pkg
    local -a new_tools=()
    # Only report user-facing programs that APT actually had to install.
    local -A names=([ngspice]=Ngspice [irsim]=IRSIM [klayout]=KLayout [podman]=Podman
        [graphviz]=Graphviz [xdot]=xdot [iverilog]='Icarus Verilog (Ubuntu)' [gcc-riscv64-unknown-elf]='RISC-V GCC'
        [binutils-riscv64-unknown-elf]='RISC-V binutils')
    if (( !no_apt )); then
        for pkg in "${packages[@]}"; do
            if [[ $pkg == iverilog ]] && has digital && (( !deps_only )); then continue; fi
            if [[ -v names[$pkg] ]] && ! package_present "$pkg"; then
                new_tools+=("${names[$pkg]}")
            fi
        done
        command -v sudo >/dev/null || die 'Ask an administrator to install sudo or provision the --dry-run package list.'
        sudo apt-get -o Acquire::Retries=3 -o APT::Update::Error-Mode=any update
        apt-get -s --no-remove install "${packages[@]}" >/dev/null ||
            die 'APT could not resolve the list. Check Ubuntu main and universe, your mirrors and held packages.'
        sudo apt-get -o Acquire::Retries=3 -y --no-remove install "${packages[@]}"
    fi
    check_packages
    installed "${new_tools[@]}"
}

check_packages() {
    local pkg
    local -a missing=()
    for pkg in "${packages[@]}"; do
        package_present "$pkg" || missing+=("$pkg")
    done
    if (( ${#missing[@]} )); then
        die "Missing Ubuntu packages (${#missing[@]}): ${missing[*]}. Run --deps-only with the same groups."
    fi
}

# Content pins for the Linux x86-64 downloads. For ORFS the full Git object ID
# fixes both the flow code and the hashes used by pip.
orfs_rev=1c2948c95624a25774aedc459500cb53ee7d5f90
sky_rev=0fe599b2afb6708d281543108caf8310912f54af
road_tag=26Q4-5229-g4460b8d2ae
ol_image=ghcr.io/efabless/openlane2@sha256:37c3bd4ea0534a276cb2deb88d601044857bad2807b9bc5b36efe9d02c62624e
declare -A sha url
asset() { sha[$1]=$2; url[$1]=$3; }
source_asset() { asset "$1.tgz" "$2" "https://codeload.github.com/$3/tar.gz/$4"; }
asset oss.tgz 2c4bf79b845b1b8b53762ab16326ba1833221b7d169df0c3a58999d9340d9d23 \
    https://github.com/YosysHQ/oss-cad-suite-build/releases/download/2026-12-31/oss-cad-suite-linux-x64-20261231.tgz
asset openroad.tgz a20819df2b352e250c42b5aa1cab2b82e549b64a469291f17dc2911f5f039852 \
    "https://github.com/The-OpenROAD-Project/OpenROAD/releases/download/$road_tag/openroad-$road_tag-linux-x86_64.tar.gz"
source_asset magic 33a5d100e9a0ae9d81177dc68c8cf626c8c6335a8eaf5f69c8fb356e7605a91e RTimothyEdwards/magic c0c9c8f4e1b47137ecb867df328c3bf1b181902c
source_asset netgen e4fff0b36cbccfbadb50984d8cfa6d2804b97ccbd149bfecb36e69961c97f799 RTimothyEdwards/netgen 91972c787d8a581f8d1b3a2f193319de21b3b14b
source_asset xschem 3c2c596c636d1cf18a55a00e50f41d032a5f4e1e49e55d6f6a57c132e6450853 StefanSchippers/xschem 3621d7bb84a7cd9cf5532c9d65526890d862decb
source_asset cudd 5fe145041c594689e6e7cf4cd623d5f2b7c36261708be8c9a72aed72cf67acce ivmai/cudd refs/tags/cudd-3.0.0
source_asset sta 7fc6465ef5a25fa8f7c4f9964dc8a35b4d5da80ba745e7188e8aabf62d8341db The-OpenROAD-Project/OpenSTA 80ffd6de1bec95ecd3b2db9fecfd841543eb8b07
source_asset timer 14e4d854c67d9806fe5353eefa3640552d1c9fa60d1ac18ccc7dc862c9caf2a5 OpenTimer/OpenTimer cd0565fc7a720368e75751c717be92d76350ee8d
source_asset asap7 e834a97c37dd67f72459876283725890bfe74fc8413a3627529a43903f4879e5 The-OpenROAD-Project/asap7_pdk_r1p7 58d72c9d291e186a77468586ab0c43d8a21eda6a
sky_base=https://github.com/fossi-foundation/ciel-releases/releases/download/sky130-$sky_rev
asset common.tar.zst 970d671d28ffcc4dcc9bc9c22d5ed3924c4ec308751fa8536b195eb2d60c3209 "$sky_base/common.tar.zst"
asset sky130_fd_pr.tar.zst c1cee2a6c1c40fb9dc652cfdbf917a1dee19e18ee071fad85a41c52befd5b7a6 "$sky_base/sky130_fd_pr.tar.zst"
asset sky130_fd_io.tar.zst 209dc12c8375ba98465713bd85200db76e003da578c2b54fa3be2edf8b184082 "$sky_base/sky130_fd_io.tar.zst"
asset sky130_fd_sc_hd.tar.zst 0612e9d8f5bab0a9d44fc429e31920302ef483b3e7832639fc23442970384013 "$sky_base/sky130_fd_sc_hd.tar.zst"

check_file() { [[ -s $1 ]] || die "Missing or empty file: $1"; }
check_bin() { [[ -x $1 && -f $1 && -s $1 ]] || die "Missing or empty executable: $1"; }
valid_hash() { [[ $(sha256sum < "$1") == "$2  -" ]]; }
unpack() {
    local key=$1 target=$2 strip=${3:-1} archive="$cache/$1" part
    if [[ ! -f $archive ]] || ! valid_hash "$archive" "${sha[$key]}"; then
        note "Downloading $key"
        part=$(mktemp "$cache/.download.XXXXXXXX")
        curl --fail --location --silent --show-error --proto '=https' --proto-redir '=https' \
            --connect-timeout 30 --speed-limit 1024 --speed-time 120 --retry 3 \
            --output "$part" "${url[$key]}" || { rm -f -- "$part"; die "Download failed for $key"; }
        valid_hash "$part" "${sha[$key]}" || { rm -f -- "$part"; die "Checksum mismatch for $key"; }
        mv -fT -- "$part" "$archive"
    fi
    printf 'Verified SHA-256  %s  %s\n' "${sha[$key]}" "$key"
    mkdir -p "$target"
    tar --no-same-owner --strip-components="$strip" -xf "$archive" -C "$target"
}

# Check each tool in the suite before publishing a single success message.
suite_bins=(iverilog vvp verilator gtkwave yosys yosys-abc sby z3)
check_suite() {
    local exe
    for exe in "${suite_bins[@]}"; do check_bin "$1/bin/$exe"; done
}

report_component() {
    case $1 in
        oss) installed 'Icarus Verilog' vvp Verilator GTKWave Yosys ABC SymbiYosys Z3 ;;
        pdks) installed 'SKY130A PDK' 'SKY130B PDK' ;;
        asap7) installed 'ASAP7 PDK' ;;
        magic) installed Magic ;;
        netgen) installed 'Netgen LVS' ;;
        xschem) installed Xschem ;;
        cudd) installed CUDD ;;
        sta) installed OpenSTA ;;
        timer) installed OpenTimer ;;
        orfs) installed 'OpenROAD Flow Scripts' ;;
        openroad) installed OpenROAD ;;
        python) installed 'ORFS Python environment' ;;
    esac
}

check_component() {
    local name=$1 dir=$2 probe=$3
    if [[ $probe == bin/* ]]; then check_bin "$dir/$probe"; else check_file "$dir/$probe"; fi
    if [[ $name == oss ]]; then check_suite "$dir"; fi
}

# Use a unique output path per completed build. This also keeps embedded Tcl
# and Python paths valid. Only publish the new symlink after all steps succeed.
component() {
    local name=$1 revision=$2 builder=$3 probe=$4 dest tmp_link
    if [[ -f $root/$name/.revision && $(<"$root/$name/.revision") == "$revision" ]]; then
        # The checks exit on failure. Isolate them so a damaged release can be rebuilt.
        if (check_component "$name" "$root/$name" "$probe") 2>/dev/null; then
            echo "Reusing $name ($revision)"
            return
        fi
        note "Rebuilding incomplete component $name"
    fi
    note "Installing $name ($revision)"
    dest=$(mktemp -d "$root/releases/$name.XXXXXXXX")
    "$builder" "$dest" "$name"
    check_component "$name" "$dest" "$probe"
    printf '%s\n' "$revision" > "$dest/.revision"
    tmp_link="$work/link-$name"
    ln -s "$dest" "$tmp_link"
    mv -Tf "$tmp_link" "$root/$name"
    report_component "$name"
}

build_binary() { unpack "$2.tgz" "$1"; }
build_sky() {
    local item
    for item in common sky130_fd_pr sky130_fd_io sky130_fd_sc_hd; do
        unpack "$item.tar.zst" "$1" 0
    done
}
build_autotools() {
    local dest=$1 name=$2 src="$work/$2"
    unpack "$name.tgz" "$src"
    (
        cd "$src"
        case $name in
            cudd) autoreconf -fi; ./configure --prefix="$dest" --enable-silent-rules ;;
            magic|netgen) ./configure --prefix="$dest" --with-tcl=/usr/lib/tcl8.6 --with-tk=/usr/lib/tk8.6 ;;
            xschem) ./configure --prefix="$dest" ;;
        esac
        make -j"$jobs"
        make install
    )
}
build_timing() {
    local dest=$1 name=$2 src="$work/$2"
    local -a args=() targets=()
    unpack "$name.tgz" "$src"
    if [[ $name == sta ]]; then
        args+=("-DCUDD_DIR=$root/cudd" -DBUILD_TESTS=OFF)
    else
        targets+=(--target ot-shell)
    fi
    cmake -S "$src" -B "$src/build" -DCMAKE_BUILD_TYPE=Release \
          -DCMAKE_INSTALL_PREFIX="$dest" "${args[@]}"
    cmake --build "$src/build" --parallel "$jobs" "${targets[@]}"
    cmake --install "$src/build"
}
build_orfs() {
    local dest=$1
    git init -q "$dest"
    (
        cd "$dest"
        git remote add origin https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts.git
        git config remote.origin.promisor true
        git config remote.origin.partialclonefilter blob:none
        git sparse-checkout init --cone
        git sparse-checkout set etc flow/platforms/{sky130hd,sky130hs,asap7,common} \
            flow/designs/{sky130hd/gcd,asap7/gcd,src/gcd} flow/{scripts,util}
        git fetch --depth=1 --filter=blob:none origin "$orfs_rev"
        git checkout --detach FETCH_HEAD
        [[ $(git rev-parse HEAD) == "$orfs_rev" ]] || die 'ORFS commit mismatch'
    )
}
build_python() {
    local dest=$1 lock
    /usr/bin/python3 -m venv "$dest"
    for lock in pip common; do
        "$dest/bin/python3" -m pip --disable-pip-version-check install --require-hashes \
            -r "$root/orfs/etc/requirements-${lock}_lock.txt"
    done
    "$dest/bin/python3" -m pip check
}
install_native() {
    if has digital; then component oss "${sha[oss.tgz]}" build_binary bin/yosys; fi
    if has sky130; then component pdks "$sky_rev" build_sky sky130A/libs.tech/magic/sky130A.magicrc; fi
    if has asap7; then component asap7 "${sha[asap7.tgz]}" build_binary models/hspice/7nm_TT.pm; fi
    if has analog; then
        for tool in magic netgen xschem; do
            component "$tool" "${sha[$tool.tgz]}" build_autotools "bin/$tool"
        done
    fi
    if has timing; then
        component cudd "${sha[cudd.tgz]}" build_autotools include/cudd.h
        component sta "${sha[sta.tgz]}" build_timing bin/sta
        component timer "${sha[timer.tgz]}" build_timing bin/ot-shell
    fi
    if has orfs; then component orfs "$orfs_rev" build_orfs flow/platforms/sky130hd/rcx_patterns.rules; fi
    if has physical; then
        component openroad "$road_tag" build_binary bin/openroad
        component python "$orfs_rev" build_python bin/python3
    fi
}

publish_environment() {
    cat > "$work/activate" <<'ENV'
# shellcheck shell=bash
# Silicon Craft VLSI | Source in Bash to activate the private tools for this shell.
_sc_activate() {
    local old=${SC_EDA_ROOT:-} dir tool key paths=":$PATH:"
    local -a tools=(oss/bin openroad/bin magic/bin netgen/bin xschem/bin sta/bin timer/bin bin)
    if [[ -n $old ]]; then
        # Remove only the previous prefix's entries, keeping other PATH edits.
        for tool in "${tools[@]}" ./bin; do
            dir="$old/$tool"
            paths=${paths//":$dir:"/:}
        done
        # Also handle inherited environments and older activation scripts.
        if [[ ${PDK_ROOT:-} == "$old/pdks" ]]; then unset PDK_ROOT PDK SKY130A SKY130B; fi
        if [[ ${ORFS_ROOT:-} == "$old/orfs" ]]; then unset ORFS_ROOT ASAP7_PLATFORM SKY130HD_PLATFORM; fi
        if [[ ${ASAP7_PDK:-} == "$old/asap7" ]]; then unset ASAP7_PDK; fi
        for key in "${!_sc_eda_saved[@]}"; do export "$key=${_sc_eda_saved[$key]}"; done
    fi
    export SC_EDA_ROOT=$1
    for tool in "${tools[@]}"; do
        dir="$1/$tool"
        if [[ -d $dir ]]; then
            paths=${paths//":$dir:"/:}
            paths=":$dir$paths"
        fi
    done
    export PATH=${paths:1:-1}
    # Save only variables this prefix overrides, for the next switch in this shell.
    local -A settings=()
    declare -gA _sc_eda_saved=()
    if [[ -d $1/pdks/sky130A ]]; then
        settings[PDK_ROOT]="$1/pdks"
        settings[PDK]="${SC_SKY130_VARIANT:-sky130A}"
        settings[SKY130A]="$1/pdks/sky130A"
        settings[SKY130B]="$1/pdks/sky130B"
    fi
    if [[ -d $1/orfs/flow ]]; then
        settings[ORFS_ROOT]="$1/orfs"
        settings[ASAP7_PLATFORM]="$1/orfs/flow/platforms/asap7"
        settings[SKY130HD_PLATFORM]="$1/orfs/flow/platforms/sky130hd"
    fi
    if [[ -d $1/asap7 ]]; then settings[ASAP7_PDK]="$1/asap7"; fi
    for key in "${!settings[@]}"; do
        if [[ -v $key ]]; then _sc_eda_saved[$key]=${!key}; fi
        export "$key=${settings[$key]}"
    done
}
_sc_activate "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
unset -f _sc_activate
ENV
    mv -fT "$work/activate" "$root/activate"
}

publish_launchers() {
    local name
    mkdir -p "$root/bin"
    cat > "$work/launcher" <<'LAUNCH'
#!/usr/bin/env bash
set -euo pipefail
# shellcheck disable=SC1091
source "$(dirname "$0")/../activate"
case ${0##*/} in
    magic-sky130|xschem-sky130)
        [[ $PDK == sky130A || $PDK == sky130B ]] || { echo 'Use SC_SKY130_VARIANT=sky130A or sky130B.' >&2; exit 2; }
        if [[ ${0##*/} == magic-sky130 ]]; then
            exec "$SC_EDA_ROOT/magic/bin/magic" -rcfile "$PDK_ROOT/$PDK/libs.tech/magic/$PDK.magicrc" "$@"
        fi
        exec "$SC_EDA_ROOT/xschem/bin/xschem" --rcfile "$PDK_ROOT/$PDK/libs.tech/xschem/xschemrc" "$@" ;;
    sc-gcd)
        [[ $# == 1 && ( $1 == asap7 || $1 == sky130hd ) ]] ||
            { echo 'Usage: sc-gcd sky130hd|asap7' >&2; exit 2; }
        [[ $PWD =~ ^/[a-zA-Z0-9_./+-]+$ ]] || { echo 'Use a project path without spaces or shell symbols.' >&2; exit 2; }
        threads=${SC_JOBS:-2}
        [[ $threads =~ ^[1-9][0-9]{0,2}$ ]] || { echo 'Invalid SC_JOBS' >&2; exit 2; }
        out=$PWD
        export PATH="$SC_EDA_ROOT/python/bin:$PATH"
        make -C "$ORFS_ROOT/flow" DESIGN_CONFIG="./designs/$1/gcd/config.mk" WORK_HOME="$out" \
            OPENROAD_EXE="$SC_EDA_ROOT/openroad/bin/openroad" YOSYS_EXE="$SC_EDA_ROOT/oss/bin/yosys" \
            PYTHON_EXE="$SC_EDA_ROOT/python/bin/python3" NUM_CORES="$threads" SYNTH_USE_SYN=0 all
        gds="$out/results/$1/gcd/base/6_final.gds"
        [[ -s $gds ]] || { echo "Missing $gds" >&2; exit 1; }
        printf 'GDS written to %s\n' "$gds" ;;
    sc-openlane)
        [[ $# -ge 1 && -f $1 ]] || { echo 'Usage: sc-openlane project/config.json [options]' >&2; exit 2; }
        cfg=$(realpath -- "$1"); shift
        dir=$(dirname "$cfg")
        [[ $dir != / && $dir != "$HOME" && $dir != *:* ]] ||
            { echo 'Put the configuration and its design files in a dedicated project directory.' >&2; exit 2; }
        exec podman run --rm --pull=never --network=none --userns=keep-id -e HOME=/tmp \
            -v "$(realpath "$PDK_ROOT"):/pdks:ro" -v "$dir:/design:rw" -w /design \
            "$(<"$SC_EDA_ROOT/openlane-image")" openlane --manual-pdk --pdk-root /pdks \
            --pdk sky130A "$@" "/design/${cfg##*/}" ;;
esac
LAUNCH
    for name in magic-sky130 xschem-sky130 sc-gcd sc-openlane; do
        case $name in
            magic-sky130|xschem-sky130) has analog || continue ;;
            sc-gcd) has physical || continue ;;
            sc-openlane) [[ -f $root/openlane-image ]] || continue ;;
        esac
        install -m 0755 "$work/launcher" "$work/$name"
        mv -fT "$work/$name" "$root/bin/$name"
    done
}

install_openlane() {
    note 'Installing OpenLane 2.3.10 with rootless Podman'
    podman info >/dev/null || die 'Rootless Podman cannot start. Check user namespaces and /etc/subuid and /etc/subgid. The native suite can run independently.'
    local fresh=1
    if podman image exists "$ol_image"; then
        if [[ -f $root/openlane-image && $(<"$root/openlane-image") == "$ol_image" ]]; then fresh=0; fi
    else
        podman pull "$ol_image"
    fi
    echo "$ol_image" > "$work/openlane-image"
    mv -fT "$work/openlane-image" "$root/openlane-image"
    if (( fresh )); then installed 'OpenLane 2'; else echo 'Reusing OpenLane 2'; fi
}

verify_sky130() {
    local variant tech lib
    note 'SKY130A and SKY130B models, layout, schematics, LVS and timing'
    for variant in sky130A sky130B; do
        tech="$root/pdks/$variant/libs.tech"
        lib="$root/pdks/$variant/libs.ref"
        check_file "$tech/magic/$variant.magicrc"
        check_file "$tech/xschem/xschemrc"
        check_file "$tech/netgen/${variant}_setup.tcl"
        check_file "$tech/ngspice/sky130.lib.spice"
        check_file "$tech/openlane/config.tcl"
        check_file "$lib/sky130_fd_pr/lef/sky130_fd_pr.lef"
        check_file "$lib/sky130_fd_io/gds/sky130_fd_io.gds"
        check_file "$lib/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib"
        check_file "$lib/sky130_fd_sc_hd/gds/sky130_fd_sc_hd.gds"
    done
}

verify_asap7() {
    local variant platform
    note 'ASAP7 predictive kit, model corners and 7.5-track library'
    for variant in TT FF SS; do check_file "$root/asap7/models/hspice/7nm_$variant.pm"; done
    check_file "$root/asap7/docs/asap7_drm_201207a.pdf"
    [[ $(git -C "$root/orfs" rev-parse HEAD) == "$orfs_rev" ]] || die 'Unexpected ORFS revision'
    platform=$root/orfs/flow/platforms/asap7
    check_file "$platform/lef/asap7_tech_1x_201209.lef"
    check_file "$platform/lef/asap7sc7p5t_28_R_1x_220121a.lef"
    check_file "$platform/lib/NLDM/asap7sc7p5t_SIMPLE_RVT_TT_nldm_211120.lib.gz"
    check_file "$platform/gds/asap7sc7p5t_28_R_220121a.gds"
}

verify_digital() {
    note 'RTL simulation, lint and synthesis'
    check_suite "$root/oss"
    "$root/oss/bin/yosys" -V
    "$root/oss/bin/verilator" --version
    "$root/oss/bin/sby" --version
    "$root/oss/bin/z3" --version
    cat > gate.v <<'RTL'
module gate(input a, b, output y);
  assign y = a & b;
endmodule
RTL
    cat > tb.v <<'TB'
module tb;
  reg a, b; wire y;
  gate dut(a,b,y);
  initial begin
    a=1; b=0; #1; if (y !== 0) $fatal;
    b=1; #1; if (y !== 1) $fatal;
    $display("RTL_PASS");
  end
endmodule
TB
    "$root/oss/bin/iverilog" -g2012 -o sim gate.v tb.v
    "$root/oss/bin/vvp" sim | grep -F RTL_PASS
    "$root/oss/bin/verilator" --lint-only gate.v
    "$root/oss/bin/yosys" -q -p 'read_verilog gate.v; synth -top gate; check -assert; write_json gate.json'
    check_file gate.json
}

verify_analog() {
    local tool variant
    note 'SKY130 Magic, Xschem, KLayout, transistor simulation and Netgen LVS'
    for tool in ngspice klayout irsim; do check_bin "/usr/bin/$tool"; done
    /usr/bin/klayout -v
    "$root/magic/bin/magic" --version
    "$root/bin/xschem-sky130" --version
    cat > xschem-test.tcl <<'TCL'
set out [open xschem-libs.txt w]
puts $out $XSCHEM_LIBRARY_PATH
close $out
TCL
    for variant in sky130A sky130B; do
        HOME="$work" SC_SKY130_VARIANT="$variant" timeout 30 "$root/bin/xschem-sky130" \
            -x --command "source $work/xschem-test.tcl; exit"
        grep -Fq "$root/pdks/$variant/libs.tech/xschem" xschem-libs.txt ||
            die "Xschem did not load $variant"
        echo "XSCHEM_PASS $variant"
    done
    cat > tech.tcl <<'TCL'
puts "MAGIC_TECH=[tech name]"
quit -noprompt
TCL
    for variant in sky130A sky130B; do
        HOME="$work" SC_SKY130_VARIANT="$variant" timeout 45 "$root/bin/magic-sky130" \
            -dnull -noconsole tech.tcl >magic.log 2>&1
        grep -F "MAGIC_TECH=$variant" magic.log || { cat magic.log; die "Magic did not load $variant"; }
    done
    cat > fet.sp <<SPICE
Silicon Craft SKY130 DC test
.lib "$root/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" tt
Vd d 0 1.8
Vg g 0 1.8
X1 d g 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
.control
op
if i(Vd) < 0
echo SC_FET_PASS
end
quit
.endc
.end
SPICE
    timeout 180 /usr/bin/ngspice -n -b fet.sp >spice.log 2>&1 || { tail -30 spice.log; die 'Ngspice failed'; }
    grep -F SC_FET_PASS spice.log || { tail -30 spice.log; die 'SKY130 transistor current check failed'; }
    printf '.subckt pair a b\nR1 a b 1000\n.ends pair\n' > layout.sp
    cp layout.sp schematic.sp
    timeout 45 "$root/netgen/bin/netgen" -batch lvs 'layout.sp pair' 'schematic.sp pair' \
        "$root/pdks/sky130A/libs.tech/netgen/sky130A_setup.tcl" lvs.out >netgen.log 2>&1 ||
        { tail -30 netgen.log; die 'Netgen failed'; }
    grep -i 'circuits match' lvs.out || { tail -30 netgen.log; die 'LVS comparison failed'; }
}

verify_timing() {
    note 'Standalone timing engines'
    "$root/sta/bin/sta" -version
    "$root/timer/bin/ot-shell" --version
    printf 'help\nexit\n' | timeout 30 "$root/timer/bin/ot-shell" > timer.log
    grep -q 'read_celllib' timer.log || { cat timer.log; die 'OpenTimer command check failed'; }
}

verify_riscv() {
    note 'Bare-metal RISC-V compilation'
    /usr/bin/riscv64-unknown-elf-gcc -dumpfullversion
    echo 'int add(int a, int b) { return a+b; }' | /usr/bin/riscv64-unknown-elf-gcc \
        -march=rv32i -mabi=ilp32 -ffreestanding -x c -c -o add.o -
    /usr/bin/riscv64-unknown-elf-objdump -f add.o | grep -F 'elf32-littleriscv'
}

verify_physical() {
    local platform
    note 'Loading the digital libraries into OpenROAD'
    "$root/openroad/bin/openroad" -version
    "$root/python/bin/python3" -m pip check
    "$root/python/bin/python3" -c 'import klayout.db, yaml, numpy, pandas'
    check_file "$root/orfs/flow/platforms/sky130hd/rcx_patterns.rules"
    check_file "$root/orfs/flow/platforms/asap7/rcx_patterns.rules"
    check_file "$root/orfs/flow/designs/src/gcd/gcd.v"
    check_bin "$root/bin/sc-gcd"
    cat > read.tcl <<'TCL'
set p $::env(SC_PLATFORM)
if {[file tail $p] eq "asap7"} {
  read_lef $p/lef/asap7_tech_1x_201209.lef
  read_lef $p/lef/asap7sc7p5t_28_R_1x_220121a.lef
  read_liberty $p/lib/NLDM/asap7sc7p5t_SIMPLE_RVT_TT_nldm_211120.lib.gz
} else {
  read_lef $p/lef/sky130_fd_sc_hd.tlef
  read_lef $p/lef/sky130_fd_sc_hd_merged.lef
  read_liberty $p/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
}
if {[llength [get_lib_cells *]] == 0} {error "No library cells found"}
puts "LIBRARY_PASS [file tail $p]"
TCL
    for platform in sky130hd asap7; do
        SC_PLATFORM="$root/orfs/flow/platforms/$platform" "$root/openroad/bin/openroad" \
            -no_init -exit read.tcl > "$platform.log" 2>&1 || { tail -30 "$platform.log"; die "Cannot read $platform"; }
        grep -F "LIBRARY_PASS $platform" "$platform.log"
    done
}

verify_openlane() {
    note 'OpenLane 2 image'
    check_bin "$root/bin/sc-openlane"
    check_file "$root/openlane-image"
    [[ $(<"$root/openlane-image") == "$ol_image" ]] || die 'Unexpected OpenLane image'
    podman run --rm --pull=never --network=none --userns=keep-id -e HOME=/tmp "$ol_image" openlane --version
}

# Each test runs outside the source tree. Check the managed executables
# directly so a user's previous installation cannot hide a failed build.
verify_installation() (
    local group
    cd "$work"
    check_file "$activation"
    # shellcheck source=/dev/null
    source "$activation"
    for group in sky130 asap7 digital analog timing riscv physical openlane; do
        if has "$group"; then "verify_$group"; fi
    done
)

cleanup() {
    local result=$?
    if (( result != 0 )); then
        printf 'Installation or verification failed (status %d). Check the first error above.\n' "$result" >&2
        if [[ -n ${log:-} ]]; then printf 'See %s\n' "$log" >&2; fi
    fi
    rm -rf -- "$work"
}

lock_prefix() {
    local marker="$root/.sc-eda"
    if (( verify )); then
        [[ -d $root && -f $marker ]] || die "No Silicon Craft installation at $root"
    else
        mkdir -p "$root"
        [[ -w $root ]] || die 'Use a writable prefix.'
    fi
    [[ -O $root ]] || die 'Use a private prefix owned by your user.'
    if [[ ! -e $marker && ! -L $marker ]]; then
        [[ -z $(ls -A "$root") ]] || die "Refusing to adopt nonempty directory: $root"
        (set -C; printf 'SiliconCraft-V3\n' > "$marker")
    fi
    [[ -f $marker && ! -L $marker && -O $marker && $(<"$marker") == SiliconCraft-V3 ]] ||
        die 'Unexpected installation marker'
    exec 9<"$marker"
    if (( verify )); then
        flock -sn 9 || die 'Another installer is running for this prefix.'
    else
        flock -n 9 || die 'Another installer or verification is running for this prefix.'
    fi
}

prepare_workspace() {
    local free_mb
    lock_prefix
    activation=$root/activate
    if (( verify )); then
        # Existing v3.0.0 installations used env.sh.
        if [[ ! -e $activation && -f $root/env.sh ]]; then activation=$root/env.sh; fi
        work=$(mktemp -d /tmp/sc-eda-verify.XXXXXXXX)
        return
    fi
    mkdir -p "$root"/{logs,releases} "$cache"
    log="$root/logs/install-$(date +%Y%m%d-%H%M%S)-$$.log"
    exec > >(tee -a "$log") 2>&1
    printf 'Log: %s\n' "$log"
    free_mb=$(df -Pm "$root" | awk 'NR==2 {print $4}')
    printf 'Free space on target filesystem: %s MiB\n' "$free_mb"
    if (( free_mb < 15360 )); then
        echo 'Warning: reserve at least 15 GiB for a fresh native installation and more for OpenLane.'
    fi
    work=$(mktemp -d "$root/work.XXXXXXXX")
}

main() {
    parse_options "$@"
    resolve_packages
    print_plan
    if (( dry )); then echo 'Dry run complete. Nothing changed.'; return; fi
    check_host
    if (( check_deps || deps_only )); then
        if (( check_deps )); then check_packages; else install_deps; fi
        note 'Ubuntu dependency checks passed.'
        return
    fi

    prepare_workspace
    trap cleanup EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    if (( !verify )); then
        install_deps
        dpkg-query -W -f='${Package}\t${Version}\n' "${packages[@]}" > "$log.packages"
    fi
    # Use the selected prefix even if a different EDA setup was already active.
    unset PYTHONHOME PYTHONPATH VIRTUAL_ENV VERILATOR_ROOT
    export PATH=/usr/bin:/bin:/usr/sbin:/sbin
    if (( !verify )); then
        install_native
        publish_environment
        publish_launchers
        if has openlane; then install_openlane; publish_launchers; fi
    fi
    verify_installation
    note 'All requested verification checks passed.'
    printf 'Activate in Bash with: source %q\n' "$activation"
    if has physical; then echo 'In your project directory, run sc-gcd sky130hd or sc-gcd asap7.'; fi
}

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then main "$@"; fi
