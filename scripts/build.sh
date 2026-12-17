#!/bin/bash

set -euo pipefail

# This script is used to minify images in the project.

OUT="./dist/generated/"
rm -rf $OUT
mkdir -p $OUT/data $OUT/fullres $OUT/halfres $OUT/social

convert=convert
if [ -x "$(command -v magick)" ]; then
    convert=magick
fi

##########################
# Copy Overlay SVGs
##########################
for file in $(find ./data -name '*.svg'); do
    cp $file $OUT/fullres/$(basename $file)
done

##########################
# fullres
##########################
for file in $(find ./data -name '*.png'); do
    cp -v "$file" "$OUT/fullres/$(basename $file)"
done

for file in "$OUT"/fullres/*.png; do
    name=$(basename "$file" .png)
    echo "Converting $name to WebP and OpenGraph"
    "$convert" "$file" \
        \( +clone -quality 50 -resize 50% -write "$OUT/halfres/$name.webp" +delete \) \
        -background transparent -resize x630 -gravity center -extent 1200x630 \
        -quality 50 -write "$OUT/social/$name.webp" \
        -background black -alpha remove -alpha off -quality 85 "$OUT/social/$name.jpg"
done

##########################
# Combine JSONs
##########################
files=$(find ./$OUT/fullres -name '*.png')
for file in $files; do
    basename=$(basename $file)
    export name=${basename%.*}
    export width=$(identify -format "%[w]" $file)
    export height=$(identify -format "%[h]" $file)
    cp ./data/${name}.json $OUT/data/${name}.json
    yq -i -o json '.src = strenv(name)' $OUT/data/${name}.json
    yq -i -o json '.width = env(width)' $OUT/data/${name}.json
    yq -i -o json '.height = env(height)' $OUT/data/${name}.json
    echo "Creating JSON for $name"
done

yq ea '[.]' -o json $OUT/data/*.json > $OUT/data.json
rm -rf $OUT/data
python3 scripts/contact_sheet.py
python3 -B scripts/test_contact_sheet.py
