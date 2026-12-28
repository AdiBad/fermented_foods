#!/usr/bin/env bash

out="${1:?Usage: $0 <output_folder>}/tax_db"
mkdir -p "$out"

for i in 1 2 3 4 5; do
  if sylph-tax download --download-to "$out"; then
    ls -lh "$out"
    exit 0
  fi
  echo "Attempt $i failed, waiting 60 s"
  sleep 60
done

echo "Download failed after 5 attempts" >&2
exit 1