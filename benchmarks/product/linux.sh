#!/bin/sh
set -eu
mkdir /work
cd /work
cp -a /src/go.mod /src/go.sum /src/cmd /src/internal /src/incidents /src/lab /src/scripts /src/tests /src/benchmarks .
go version
go mod verify
go test ./...
go test -race ./...
go vet ./...
mkdir /tmp/install
GOBIN=/tmp/install CGO_ENABLED=0 go install -mod=readonly -trimpath -buildvcs=false ./cmd/runwitness
cmp /tmp/install/runwitness /src/dist/v0.1.0-beta.1/runwitness-linux-amd64
cd /src/dist/v0.1.0-beta.1
sha256sum -c SHA256SUMS
cd /tmp/install
./runwitness version
./runwitness doctor --offline
./runwitness demo --offline --output case
./runwitness triage case
./runwitness coverage case
./runwitness gaps case
digest=$(sha256sum case/manifest.json | cut -d ' ' -f 1)
./runwitness verify case --strict --digest "$digest"
./runwitness triage case --json > queue.json
./runwitness export case --format markdown --output summary.md
./runwitness report case --json > report-copy.json
cmp case/report.json report-copy.json
echo 'Linux amd64 clean installation and offline workflow passed'
