#!/bin/sh
set -eu
cd "$(dirname "$0")"
model='google/madlad400-3b-mt'
revision='fa184c675da0b5c9e1c8694fccd4e12e2d422094'
dir='models/madlad400-3b-mt'
mkdir -p "$dir"
for f in config.json generation_config.json added_tokens.json special_tokens_map.json tokenizer_config.json spiece.model tokenizer.json model.safetensors; do
  if [ ! -s "$dir/$f" ]; then
    echo "Downloading $f" >&2
    curl -fL --retry 2 --connect-timeout 30 -o "$dir/$f.part" "https://huggingface.co/$model/resolve/$revision/$f?download=true"
    mv "$dir/$f.part" "$dir/$f"
  fi
done
printf '%s  %s\n' '66ff5f8fcaf92291da486fdfbd4d5233cec90e1359348a56e3172c978b3a76d4' "$dir/model.safetensors" | shasum -a 256 -c -
