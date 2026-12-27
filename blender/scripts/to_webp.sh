#!/bin/sh
# Turn finished PNG renders into the pictures the site uses. Needs ffmpeg. Run from blender/scripts.
for f in out/*.png; do ffmpeg -v error -y -i "$f" -c:v libwebp -quality 84 "../../img/$(basename "$f" .png).webp"; done
for f in out/seq/*.png; do ffmpeg -v error -y -i "$f" -c:v libwebp -quality 78 "../../seq/$(basename "$f" .png).webp"; done
