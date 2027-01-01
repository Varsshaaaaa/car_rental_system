#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

npx --yes @openapitools/openapi-generator-cli generate \
  -i http://localhost:8000/openapi.json \
  -g python \
  -o car_rental_sdk \
  --additional-properties=packageName=car_rental_sdk
