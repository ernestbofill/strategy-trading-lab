#!/usr/bin/env bash
# The backend tests on a local database, as CI runs them: PostgreSQL 16 and RustFS in Docker (backend/test-services.yml),
# migrations.sql applied, the bucket made, then `dotnet test` with CI's variables and without .env.local (STL_NO_DOTENV).
# Minutes instead of the half hour the [NeonFact] tests take against the Neon dev branch over the internet.
#
# Usage, from anywhere (Mac, Linux, Git Bash on Windows; Docker running):
#   backend/scripts/test-local.sh [dotnet test arguments, e.g. --filter FullyQualifiedName~EngineTests]
#   backend/scripts/test-local.sh --down    # throw the services away
# The services stay up between runs; each run starts from a fresh database (dropped and migrated again).
set -euo pipefail
cd "$(dirname "$0")/.."
compose=(docker compose -f test-services.yml)

if [[ "${1:-}" == "--down" ]]; then "${compose[@]}" down; exit; fi

"${compose[@]}" up -d --wait 2>/dev/null || "${compose[@]}" up -d
for i in $(seq 1 30); do "${compose[@]}" exec -T postgres pg_isready -U stl -q && break; sleep 1; done

# A fresh database each run, with the schema the deploy applies.
"${compose[@]}" exec -T postgres psql -U stl -d postgres -q -c "drop database if exists stl_test with (force)" -c "create database stl_test"
"${compose[@]}" exec -T postgres psql -U stl -d stl_test -v ON_ERROR_STOP=1 -q < migrations.sql

# The bucket neon.ts declares, made with the AWS CLI's image (no local install), emptied first.
for i in $(seq 1 30); do curl -s -o /dev/null http://127.0.0.1:59000 && break; sleep 1; done
aws() {
  MSYS_NO_PATHCONV=1 docker run --rm --add-host=host.docker.internal:host-gateway -e AWS_ACCESS_KEY_ID=stl-ci -e AWS_SECRET_ACCESS_KEY=stl-ci-secret -e AWS_REGION=us-east-1 \
    amazon/aws-cli:2.27.50 --endpoint-url http://host.docker.internal:59000 "$@"
}
aws s3 rb s3://assets --force >/dev/null 2>&1 || true
aws s3 mb s3://assets >/dev/null

export STL_NO_DOTENV=true
export ConnectionStrings__Default="Host=127.0.0.1;Port=55432;Database=stl_test;Username=stl;Password=stl"
export DATABASE_URL="postgresql://stl:stl@127.0.0.1:55432/stl_test?sslmode=disable"
export AWS_ENDPOINT_URL_S3=http://127.0.0.1:59000 AWS_REGION=us-east-1 AWS_ACCESS_KEY_ID=stl-ci AWS_SECRET_ACCESS_KEY=stl-ci-secret
export NO_PROXY=localhost,127.0.0.1
dotnet test "$@"
