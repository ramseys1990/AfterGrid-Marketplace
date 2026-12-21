#!/usr/bin/env bash
# Isolated, temporary directories on a clean Actions runner only.
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
test "$(docker image inspect "$IMAGE" --format '{{.Architecture}}')" = "$ARCH"
root=$(mktemp -d)
id=
cleanup() {
  if [[ -n "$id" ]]; then docker rm -f "$id" >/dev/null; fi
  rm -rf -- "$root"
}
trap cleanup EXIT
args=(--network none --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges
      --user "$(id -u):$(id -g)" -v "$PWD/source/modules/routing:/aftergrid:ro")
stage() {
  /usr/bin/time -f 'Import peak RSS %M KiB elapsed %e seconds' \
    python3 pilot/graph/stage.py "$root" "package/$1" "$1" "$2"
  test -z "$(find "$root" -name '*.pbf' -o -name .aftergrid-source)"
}
switch_slot() {
  for action in check select; do
    docker run --rm "${args[@]}" -v "$root:/routing" --entrypoint /bin/sh "$IMAGE" /aftergrid/switch.sh "$action" "$1"
  done
  test "$(cat "$root/active-slot")" = "$1"
}
start() {
  id=$(docker run -d "${args[@]}" --memory=512m --memory-swap=512m \
    -v "$root:/routing:ro" --entrypoint /bin/sh "$IMAGE" /aftergrid/serve.sh)
}
routes() {
  docker exec -i "$id" python3 - "$1" < pilot/graph/route.py
  echo "Peak bytes for $1"
  docker exec "$id" cat /sys/fs/cgroup/memory.peak
  docker exec "$id" grep -qx 'oom_kill 0' /sys/fs/cgroup/memory.events
}
stop() {
  docker rm -f "$id" >/dev/null
  id=
}
# Match the pilot's light serving profile, only inside this checkout.
sed -i 's/--mjolnir-max-cache-size 134217728/--mjolnir-max-cache-size 33554432/' source/modules/routing/config.sh
sed -i 's@valhalla_service /tmp/valhalla.json 2@valhalla_service /tmp/valhalla.json 1@' source/modules/routing/serve.sh
grep -q '33554432' source/modules/routing/config.sh
grep -q 'valhalla.json 1' source/modules/routing/serve.sh
stage liechtenstein "$SMALL"
start
routes liechtenstein
original=$(docker inspect --format '{{.State.StartedAt}}' "$id")
find "$root/tiles" -type f -print0 | sort -z | xargs -0 sha256sum > retained.sha256
stage carolinas-ga "$REGIONAL"
test ! -e "$root/active-slot"
test "$(docker inspect --format '{{.State.StartedAt}}' "$id")" = "$original"
routes liechtenstein
stop
switch_slot tiles-next
start
routes carolinas-ga
stop
switch_slot tiles
start
routes liechtenstein
sha256sum --quiet -c retained.sha256
test -f "$root/tiles-next/.aftergrid-ready"
echo "Verified offline graph transfer, selection and rollback on $ARCH"
