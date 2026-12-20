#!/bin/bash
# Compile the unmodified FFT logo at the pixel sizes required by each launcher.
set -eu
cd "$(dirname "$0")"
src=${1:-../../assets/fft-logo.png}
res=source/FFT_Android/app/src/main/res
ios=source/FFT_iOS/FFT/Assets.xcassets/AppIcon.appiconset
for f in "$ios"/*.png; do
 name=$(basename "$f" .png)
 spec=${name#Icon-}
 n=${spec%@*}
 if [[ $spec == *@* ]]; then n=$((n * ${spec: -2:1})); fi
 convert "$src" -resize "${n}x$n" -strip "PNG24:$f"
done
# Round launcher safe zone, including the lower corners of the FFT wordmark.
for d in mdpi:48 hdpi:72 xhdpi:96 xxhdpi:144 xxxhdpi:192; do
 n=${d#*:}; dir="$res/mipmap-${d%:*}"
 convert "$src" -resize "${n}x$n" -strip "PNG24:$dir/ic_launcher.png"
 r=$((n*85/100))
 convert "$src" -resize "${r}x$r" -gravity center -background '#071526' -extent "${n}x$n" \
    \( -size "${n}x$n" xc:black -fill white -draw "circle $((n/2)),$((n/2)) $((n/2)),0" \) -compose CopyOpacity -composite -strip "PNG32:$dir/ic_launcher_round.png"
done
# Adaptive layer is 108 dp. Keep all visible detail inside a 66 dp circle.
fg="$res/drawable-xxxhdpi/ic_launcher_foreground.png"
convert "$src" -fuzz 14% -transparent '#071526' -resize 238x238 -gravity center -background none -extent 432x432 -strip "PNG32:$fg"
convert "$fg" -channel RGB -evaluate set 100% +channel -strip "PNG32:$res/drawable-xxxhdpi/ic_launcher_monochrome.png"
