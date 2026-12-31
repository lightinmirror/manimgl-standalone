#!/bin/sh
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$root/out/manimgl-x86_64" "$root/examples/orbit.py" "$root/tests/tex_regression.py" "$tmp/"
cd "$tmp"
unset DISPLAY WAYLAND_DISPLAY PYTHONPATH PYTHONHOME
export LIBGL_ALWAYS_SOFTWARE=1
render() {
    export HOME="$tmp/home-$2" XDG_CACHE_HOME="$tmp/cache-$2" TMPDIR="$tmp/tmp-$2"
    mkdir -p "$HOME" "$XDG_CACHE_HOME" "$TMPDIR"
    ./manimgl-x86_64 "$1" "$2" -w -l
    file="videos/$2.mp4"
    result=$(ffprobe -v error -select_streams v:0 -count_frames \
        -show_entries stream=width,height,nb_read_frames -of csv=p=0 "$file")
    echo "$2 $result"
    test "$result" = "854,480,$3"
    sha256sum "$file"
}
render tex_regression.py GlyphRegression 15
render orbit.py Orbit 150
