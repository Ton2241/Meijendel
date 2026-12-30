#!/usr/bin/env bash
set -euo pipefail

ACTIVE_CONTAINER="meijendel-mysql"
CANONICAL_TAG="vwgm-mysql:9.7.4"
MYSQL_ENV="/srv/vwgm/meijendel-mysql/mysql.env"
BACKUP_DIR="/srv/vwgm/backups/vwg-m-baremetal"
BACKUP_ARCHIVE="$BACKUP_DIR/vwg-m-baremetal-latest.tar.gz"
LOCK="/srv/vwgm/deploy-state/production.lock"
STATE_FILE="/srv/vwgm/deploy-state/Meijendel.commit"
MAINT_STATE_FILE="/srv/vwgm/deploy-state/mysql-974-security-rebuild.json"
CANDIDATE_ID=""
NEW_CONTAINER_ID=""
TEST_CONTAINER_ID=""
MONITOR_FD=""
EXPECTED_DATA_MOUNT=""
SWITCH_STARTED=0
SUCCESS=0

MYSQL_ROOT_CLIENT_SCRIPT="$(cat <<'MYSQL_ROOT_CLIENT'
set -euo pipefail
client="$1"
shift
mysql_password="${MYSQL_ROOT_PASSWORD:?MYSQL_ROOT_PASSWORD ontbreekt}"
unset MYSQL_ROOT_PASSWORD
mysql_password_escaped="${mysql_password//\\/\\\\}"
mysql_password_escaped="${mysql_password_escaped//\"/\\\"}"
exec 3< <(
  printf '[client]\nuser=root\npassword="%s"\n' "$mysql_password_escaped"
)
mysql_credentials_pid=$!
mysql_status=0
"$client" --defaults-extra-file=/dev/fd/3 "$@" || mysql_status=$?
exec 3<&-
wait "$mysql_credentials_pid" 2>/dev/null || true
exit "$mysql_status"
MYSQL_ROOT_CLIENT
)"

fail() { printf 'BLOKKADE|mysql-974-security-rebuild|%s\n' "$*" >&2; exit 1; }

docker_mysql_root() {
  local container="${1:?}" client="${2:?}"
  shift 2
  docker exec -i "$container" bash -c "$MYSQL_ROOT_CLIENT_SCRIPT" \
    bash "$client" "$@"
}

version_ge() {
  local actual="${1:?}" minimum="${2:?}" first
  first="$(printf '%s\n%s\n' "$minimum" "$actual" | sort -V | head -n 1)"
  [[ "$first" == "$minimum" ]]
}

require_candidate_packages() {
  local image="${1:?}" package actual minimum
  while IFS='|' read -r package minimum; do
    actual="$(docker run --rm --network none --entrypoint rpm "$image" \
      -q --qf '%{VERSION}-%{RELEASE}\n' "$package")" || fail "pakket ontbreekt in kandidaat: $package"
    version_ge "$actual" "$minimum" ||
      fail "$package is $actual; minimaal vereist is $minimum"
    printf 'GROEN|mysql-974-pakket|%s=%s|minimaal=%s\n' "$package" "$actual" "$minimum"
  done <<'EOF'
sqlite-libs|3.34.1-12.el9_9
openssl|3.5.10-1.0.1.el9_9
openssl-libs|3.5.10-1.0.1.el9_9
zstd|1.5.5-1.el9_9.1
libzstd|1.5.5-1.el9_9.1
libxml2|2.9.13-18.el9_9.2
glibc|2.34-290.0.1.el9_9.3
glibc-common|2.34-290.0.1.el9_9.3
glibc-minimal-langpack|2.34-290.0.1.el9_9.3
curl|7.76.1-44.el9_9.1
libcurl|7.76.1-44.el9_9.1
krb5-libs|1.21.1-10.0.1.el9_9.2
EOF
}

audit_candidate_output() {
  local output="${1-}" status="${2:?}" image="${3:?}" tag="${4:?}" short attention
  [[ "$image" =~ ^sha256:[0-9a-f]{64}$ ]] || fail "ongeldige kandidaatimage voor scan"
  [[ "$status" -eq 0 || "$status" -eq 1 ]] || fail "kandidaatscan faalde technisch met status $status"
  short="${image#sha256:}"
  grep -Fxq "SAMENVATTING|kandidaat-${short:0:12}|critical=0|high=0|fix_beschikbaar=0|zonder_fix=0" <<< "$output" ||
    fail "kandidaat bevat HIGH/CRITICAL of is niet exact gescand"
  ! grep -Eq '^(URGENT|BLOKKADE)\|' <<< "$output" || fail "kandidaatscan is onvolledig"
  while IFS= read -r attention; do
    case "$attention" in
      "AANDACHT|container-hygiene|onverwachte-imagetag=$tag"|AANDACHT\|container-image\|meijendel-mysql\|*|AANDACHT\|container-image\|shiny_meijendel\|*|AANDACHT\|container-image\|shiny_meijendel_rollback_apt_*|AANDACHT\|container-image\|shiny_meijendel_rollback_brotli_*|AANDACHT\|container-image\|vwgm-shiny-rollback-* ) ;;
      *) fail "kandidaatscan bevat onverwacht aandachtspunt: $attention" ;;
    esac
  done < <(grep '^AANDACHT|' <<< "$output" || true)
}

single_rollback_name() {
  local input="${1-}" line matches=()
  while IFS= read -r line; do
    [[ "$line" =~ ^meijendel-mysql-rollback-[0-9a-f]{12}$ ]] || continue
    matches[${#matches[@]}]="$line"
  done <<< "$input"
  [[ "${#matches[@]}" -eq 1 ]] || fail "finalisatie vereist exact één MySQL-rollbackcontainer"
  printf '%s\n' "${matches[0]}"
}

ensure_no_maintenance_artifacts() {
  local names="${1-}" tags="${2-}"
  ! grep -Eq '^meijendel-mysql-(rollback|candidate)-[0-9a-f]{12}$' <<< "$names" ||
    fail "bestaande MySQL-kandidaat of -rollback vereist eerst afzonderlijke beoordeling"
  ! grep -Eq '^vwgm-mysql:(rollback|candidate)-[0-9a-f]{12}$' <<< "$tags" ||
    fail "bestaande MySQL-kandidaat- of rollbacktag vereist eerst afzonderlijke beoordeling"
}

maintenance_state_line() {
  local path="${1:?}" output
  output="$(python3 - "$path" <<'PY'
import json,re,sys
data=json.load(open(sys.argv[1],encoding='utf-8'))
patterns={
 'source_commit':r'[0-9a-f]{40}',
 'data_commit':r'[0-9a-f]{40}',
 'active_image':r'sha256:[0-9a-f]{64}',
 'rollback_container':r'meijendel-mysql-rollback-[0-9a-f]{12}',
 'rollback_image':r'sha256:[0-9a-f]{64}',
 'rollback_tag':r'vwgm-mysql:rollback-[0-9a-f]{12}',
 'data_mount':r'/srv/vwgm/[A-Za-z0-9._/-]+',
}
assert data.get('status') == 'rollback-retained'
values=[]
for key,pattern in patterns.items():
    value=data.get(key,'')
    assert isinstance(value,str) and re.fullmatch(pattern,value), key
    values.append(value)
assert data['rollback_container'].endswith(data['source_commit'][:12])
assert data['rollback_tag'].endswith(data['source_commit'][:12])
print('|'.join(values))
PY
)" || fail "ongeldige of onvolledige MySQL-onderhoudsstatus"
  printf '%s\n' "$output"
}

write_maintenance_state() {
  local tmp="$MAINT_STATE_FILE.tmp.$$"
  python3 - "$tmp" "$SOURCE_COMMIT" "$EXPECTED_DATA_COMMIT" "$CANDIDATE_ID" \
    "$PREVIOUS_CONTAINER" "$EXPECTED_OLD_IMAGE" "$PREVIOUS_TAG" "$EXPECTED_DATA_MOUNT" <<'PY'
import datetime,json,os,pathlib,sys
path=pathlib.Path(sys.argv[1])
payload={
 'status':'rollback-retained',
 'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source_commit':sys.argv[2],
 'data_commit':sys.argv[3],
 'active_image':sys.argv[4],
 'rollback_container':sys.argv[5],
 'rollback_image':sys.argv[6],
 'rollback_tag':sys.argv[7],
 'data_mount':sys.argv[8],
}
path.write_text(json.dumps(payload,indent=2,sort_keys=True)+'\n',encoding='utf-8')
os.chmod(path,0o600)
PY
  mv "$tmp" "$MAINT_STATE_FILE"
  maintenance_state_line "$MAINT_STATE_FILE" >/dev/null
}

wait_mysql() {
  local container="${1:?}" attempt version
  for attempt in $(seq 1 150); do
    # The image's initialization server exposes its Unix socket temporarily,
    # then stops before the real server starts. It disables TCP networking.
    # Require the final listener before accepting an authenticated version query.
    if docker_mysql_root "$container" mysqladmin --protocol=TCP --host=127.0.0.1 \
        --port=3306 ping --silent >/dev/null 2>&1; then
      version="$(docker_mysql_root "$container" mysql \
        --batch --skip-column-names -e 'SELECT VERSION()' 2>/dev/null || true)"
      [[ "$version" == "9.7.4" ]] && return 0
    fi
    sleep 2
  done
  docker logs --tail 160 "$container" >&2 || true
  return 1
}

smoke_status() {
  local label="${1:?}" host="${2:?}" path="${3:?}" expected="${4:?}" actual
  actual="$(curl --silent --show-error --insecure --output /dev/null \
    --write-out '%{http_code}' --resolve "$host:443:127.0.0.1" "https://$host$path")"
  [[ "$actual" == "$expected" ]] || fail "rooktest $label verwachtte $expected maar kreeg $actual"
  printf 'GROEN|mysql-974-rooktest|%s|status=%s\n' "$label" "$actual"
}

validate_backup() {
  (cd "$BACKUP_DIR" && sha256sum -c vwg-m-baremetal-latest.tar.gz.sha256)
  /srv/vwgm/vwg-m-linux-app/scripts/restore_check_backup.sh "$BACKUP_ARCHIVE"
}

create_backup() {
  local backup_status=0
  # The integral backup itself acquires the monitor flock to archive
  # the monitor state consistently. The shared production lock stays held.
  if [[ -n "$MONITOR_FD" ]]; then flock -u "$MONITOR_FD"; fi
  /usr/bin/python3 -IB /usr/local/libexec/vwgm-admin/integral_backup.py || backup_status=$?
  if [[ -n "$MONITOR_FD" ]]; then flock -x -w 1800 "$MONITOR_FD" || fail "monitorslot niet opnieuw beschikbaar"; fi
  return "$backup_status"
}


validate_image_inventory() {
  local rollback_tag="${1-}" tag mysql_seen=0 shiny_seen=0 rollback_seen=0
  while IFS= read -r tag; do
    case "$tag" in
      "$CANONICAL_TAG") mysql_seen=$((mysql_seen + 1)) ;;
      vwgm-shiny:latest) shiny_seen=$((shiny_seen + 1)) ;;
      "$rollback_tag") rollback_seen=$((rollback_seen + 1)) ;;
      vwgm-shiny:rollback-*|"<none>:<none>") ;;
      *) fail "onverwachte imagetag in eindsituatie: $tag" ;;
    esac
  done < <(docker images --format '{{.Repository}}:{{.Tag}}' | sort)
  [[ "$mysql_seen" -eq 1 && "$shiny_seen" -eq 1 ]] || fail "verplichte actieve imagetags ontbreken of zijn dubbel"
  if [[ -n "$rollback_tag" ]]; then
    [[ "$rollback_seen" -eq 1 ]] || fail "exacte MySQL-rollbacktag ontbreekt"
  else
    [[ "$rollback_seen" -eq 0 ]] || fail "onverwachte MySQL-rollbacktag aanwezig"
  fi
}

scan_candidate() {
  local tag="${1:?}" output status=0
  output="$(/usr/local/libexec/vwgm-admin/vulnerability-audit-root --image "$CANDIDATE_ID" 2>&1)" || status=$?
  printf '%s\n' "$output"
  audit_candidate_output "$output" "$status" "$CANDIDATE_ID" "$tag"
}

scan_active_with_rollback() {
  local rollback_container="${1:?}" output status=0 attention
  output="$(/usr/local/libexec/vwgm-admin/vulnerability-audit-root 2>&1)" || status=$?
  printf '%s\n' "$output"
  [[ "$status" -eq 0 || "$status" -eq 1 ]] || fail "actieve scan faalde technisch met status $status"
  grep -Fxq 'SAMENVATTING|meijendel-mysql|critical=0|high=0|fix_beschikbaar=0|zonder_fix=0' <<< "$output" ||
    fail "nieuwe actieve MySQL-image is niet 0 HIGH/0 CRITICAL"
  ! grep -Eq '^(URGENT|BLOKKADE)\|' <<< "$output" || fail "actieve scan is onvolledig"
  grep -Fq "SAMENVATTING|$rollback_container|" <<< "$output" || fail "exacte rollbackscan ontbreekt"
  while IFS= read -r attention; do
    case "$attention" in
      "AANDACHT|container-image|$rollback_container|"*|AANDACHT\|container-image\|vwgm-mysql-rollback-*|AANDACHT\|container-image\|shiny_meijendel\|*|AANDACHT\|container-image\|shiny_meijendel_rollback_apt_*|AANDACHT\|container-image\|shiny_meijendel_rollback_brotli_*|AANDACHT\|container-image\|vwgm-shiny-rollback-* ) ;;
      *) fail "actieve scan bevat onverwacht aandachtspunt: $attention" ;;
    esac
  done < <(grep '^AANDACHT|' <<< "$output" || true)
}

rollback_or_cleanup() {
  local status=$? current saved recovery=0
  trap - EXIT INT TERM HUP
  if [[ "$SUCCESS" -eq 1 ]]; then exit "$status"; fi
  set +e
  if [[ "$SWITCH_STARTED" -eq 1 ]]; then
    current="$(docker inspect --format '{{.Id}}|{{.Image}}' "$ACTIVE_CONTAINER" 2>/dev/null || true)"
    saved="$(docker inspect --format '{{.Id}}|{{.Image}}' "$PREVIOUS_CONTAINER" 2>/dev/null || true)"
    if [[ "$saved" == "$ORIGINAL_CONTAINER_ID|$EXPECTED_OLD_IMAGE" ]]; then
      if [[ -n "$current" ]]; then
        if [[ -n "$NEW_CONTAINER_ID" && "$current" == "$NEW_CONTAINER_ID|$CANDIDATE_ID" ]]; then
          docker rm -f "$ACTIVE_CONTAINER" >/dev/null || recovery=1
        else
          recovery=1
        fi
      fi
      if [[ "$recovery" -eq 0 ]]; then
        docker rename "$PREVIOUS_CONTAINER" "$ACTIVE_CONTAINER" >/dev/null || recovery=1
      fi
    elif [[ "$current" != "$ORIGINAL_CONTAINER_ID|$EXPECTED_OLD_IMAGE" ]]; then
      recovery=1
    fi
    if [[ "$recovery" -eq 0 ]]; then
      docker tag "$EXPECTED_OLD_IMAGE" "$CANONICAL_TAG" >/dev/null || recovery=1
      docker update --restart=unless-stopped "$ACTIVE_CONTAINER" >/dev/null || recovery=1
      docker start "$ACTIVE_CONTAINER" >/dev/null || recovery=1
      wait_mysql "$ACTIVE_CONTAINER" || recovery=1
      [[ "$(docker inspect --format '{{.Id}}|{{.Image}}|{{.State.Status}}' "$ACTIVE_CONTAINER")" == "$ORIGINAL_CONTAINER_ID|$EXPECTED_OLD_IMAGE|running" ]] || recovery=1
    fi
    if [[ "$recovery" -ne 0 ]]; then
      printf 'URGENT|mysql-974-terugval|niet-bevestigd; productieslot behouden\n' >&2
      exit 2
    fi
    if [[ -e "$MAINT_STATE_FILE" ]]; then
      local recorded
      recorded="$(maintenance_state_line "$MAINT_STATE_FILE")" || recovery=1
      if [[ "$recovery" -eq 0 && "$recorded" == "$SOURCE_COMMIT|$EXPECTED_DATA_COMMIT|$CANDIDATE_ID|$PREVIOUS_CONTAINER|$EXPECTED_OLD_IMAGE|$PREVIOUS_TAG|$EXPECTED_DATA_MOUNT" ]]; then
        rm -- "$MAINT_STATE_FILE" || recovery=1
      else
        recovery=1
      fi
      [[ "$recovery" -eq 0 ]] || exit 2
    fi
    printf 'GROEN|mysql-974-terugval|oude-container-exact-hersteld\n'
  fi
  # The task root and names are known absent before the trap is installed.
  # Only remove images/tags after their exact IDs have been observed.
  if [[ -n "$CANDIDATE_ID" ]]; then
    if [[ -n "$TEST_CONTAINER_ID" && "$(docker inspect --format '{{.Id}}|{{.Image}}' "$CANDIDATE_CONTAINER" 2>/dev/null || true)" == "$TEST_CONTAINER_ID|$CANDIDATE_ID" ]]; then
      docker rm -f "$CANDIDATE_CONTAINER" >/dev/null || recovery=1
    fi
    if [[ "$(docker image inspect --format '{{.Id}}' "$CANDIDATE_TAG" 2>/dev/null || true)" == "$CANDIDATE_ID" ]]; then
      docker image rm "$CANDIDATE_TAG" >/dev/null || recovery=1
    fi
    if docker image inspect "$CANDIDATE_ID" >/dev/null 2>&1 && ! docker ps -a --format '{{.Image}}' | grep -Fxq "$CANDIDATE_ID"; then
      docker image rm "$CANDIDATE_ID" >/dev/null || recovery=1
    fi
  fi
  if [[ "$(docker image inspect --format '{{.Id}}' "$PREVIOUS_TAG" 2>/dev/null || true)" == "$EXPECTED_OLD_IMAGE" ]]; then
    docker image rm "$PREVIOUS_TAG" >/dev/null || recovery=1
  fi
  if [[ "$recovery" -eq 0 ]]; then rm -rf -- "$TASK_ROOT" || recovery=1; fi
  [[ "$recovery" -eq 0 ]] || exit 2
  exit "$status"
}

finalize_current() {
  local rollback_container rollback_tag rollback_image output status=0 attention discovered
  [[ "$(docker inspect --format '{{.State.Status}}' "$ACTIVE_CONTAINER")" == "running" ]] || fail "actieve MySQL draait niet"
  [[ "$(docker inspect --format '{{.Image}}' "$ACTIVE_CONTAINER")" == "$EXPECTED_OLD_IMAGE" ]] || fail "actieve eindimage wijkt af"
  [[ "$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/var/lib/mysql"}}{{.Source}}{{end}}{{end}}' "$ACTIVE_CONTAINER")" == "$EXPECTED_DATA_MOUNT" ]] || fail "actieve datamount wijkt af"
  wait_mysql "$ACTIVE_CONTAINER" || fail "actieve MySQL werd niet gereed"
  discovered="$(single_rollback_name "$(docker ps -a --format '{{.Names}}')")" || return 1
  [[ "$discovered" == "$PREVIOUS_CONTAINER" ]] || fail "aangetroffen rollback wijkt af van de gebonden onderhoudsstatus"
  rollback_container="$PREVIOUS_CONTAINER"
  rollback_tag="$PREVIOUS_TAG"
  rollback_image="$(docker inspect --format '{{.Image}}' "$rollback_container")"
  [[ "$rollback_image" == "$EXPECTED_ROLLBACK_IMAGE" ]] || fail "rollbackimage wijkt af van de gebonden onderhoudsstatus"
  [[ "$(docker inspect --format '{{.State.Status}}' "$rollback_container")" == "exited" ]] || fail "rollbackcontainer is niet gestopt"
  [[ "$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/var/lib/mysql"}}{{.Source}}{{end}}{{end}}' "$rollback_container")" == "$EXPECTED_DATA_MOUNT" ]] || fail "rollbackcontainermount wijkt af"
  [[ "$(docker image inspect --format '{{.Id}}' "$rollback_tag")" == "$rollback_image" ]] || fail "rollbacktag wijst niet naar rollbackimage"

  docker rm "$rollback_container" >/dev/null
  docker image rm "$rollback_tag" >/dev/null
  if docker image inspect "$rollback_image" >/dev/null 2>&1; then
    docker image rm "$rollback_image" >/dev/null
  fi

  output="$(/usr/local/libexec/vwgm-admin/vulnerability-audit-root 2>&1)" || status=$?
  printf '%s\n' "$output"
  [[ "$status" -eq 0 || "$status" -eq 1 ]] || fail "eindaudit faalde technisch"
  grep -Fxq 'SAMENVATTING|meijendel-mysql|critical=0|high=0|fix_beschikbaar=0|zonder_fix=0' <<< "$output" || fail "actieve MySQL-eindscan is niet 0/0"
  ! grep -Eq '^(URGENT|BLOKKADE)\|' <<< "$output" || fail "eindaudit is onvolledig"
  while IFS= read -r attention; do
    case "$attention" in AANDACHT\|container-image\|shiny_meijendel\|*|AANDACHT\|container-image\|shiny_meijendel_rollback_apt_*|AANDACHT\|container-image\|shiny_meijendel_rollback_brotli_*|AANDACHT\|container-image\|vwgm-shiny-rollback-* ) ;; *) fail "eindaudit bevat onverwacht aandachtspunt: $attention" ;; esac
  done < <(grep '^AANDACHT|' <<< "$output" || true)
  /usr/local/libexec/vwgm-admin/check-caddy-mysql-isolation
  smoke_status publieke-home www.vwg-m.nl /welkom/index.asp 200
  smoke_status mysql-soortpagina www.vwg-m.nl '/soorten/vogel.asp?id=90' 200
  smoke_status leden-afgeschermd www.vwg-m.nl /leden/member-auth 401
  smoke_status shiny-afgeschermd www.vwg-m.nl /shiny_meijendel/ 401
  create_backup > /tmp/vwgm-mysql974-security-finalize-backup.json
  validate_backup
  grep -Fq "$EXPECTED_OLD_IMAGE" "$BACKUP_DIR/vwg-m-baremetal-latest-manifest.json" || fail "definitieve back-up mist actieve image"
  [[ "$(cat "$STATE_FILE")" == "$EXPECTED_DATA_COMMIT" ]] || fail "Meijendel-datarelease wijzigde tijdens finalisatie"
  rm -f /tmp/vwgm-mysql974-security-finalize-backup.json
  validate_image_inventory ""
  rm -f "$MAINT_STATE_FILE"
  SUCCESS=1
  printf 'GROEN|mysql-974-security-finalisatie|image=%s|mysql=9.7.4|uid=1999|high=0|critical=0|data_commit=%s\n' \
    "$EXPECTED_OLD_IMAGE" "$EXPECTED_DATA_COMMIT"
}

main() {
  [[ "$EUID" -eq 0 && ( "$#" -eq 5 || "$#" -eq 7 ) ]] || fail "root, bronmap, broncommit, actieve image, datarelease en modus vereist"
  local stage="$1" source_commit="$2" old_image="$3" data_commit="$4" finalize_only="$5"
  local mysql_user mysql_database
  [[ "$stage" =~ ^/var/tmp/vwgm-mysql974-security-root-[A-Za-z0-9_]+$ ]] || fail "ongeldige root-bronmap"
  [[ "$(stat -c '%u:%a' "$stage")" == "0:700" ]] || fail "root-bronmap moet 0700 zijn"
  [[ "$source_commit" =~ ^[0-9a-f]{40}$ && "$old_image" =~ ^sha256:[0-9a-f]{64}$ && "$data_commit" =~ ^[0-9a-f]{40}$ ]] || fail "ongeldige bronbinding"
  [[ "$finalize_only" == 0 || "$finalize_only" == 1 ]] || fail "ongeldige finalisatiemodus"

  SOURCE_COMMIT="$source_commit"
  EXPECTED_OLD_IMAGE="$old_image"
  EXPECTED_DATA_COMMIT="$data_commit"
  SHORT_COMMIT="${source_commit:0:12}"
  PREVIOUS_CONTAINER="meijendel-mysql-rollback-$SHORT_COMMIT"
  CANDIDATE_CONTAINER="meijendel-mysql-candidate-$SHORT_COMMIT"
  CANDIDATE_TAG="vwgm-mysql:candidate-$SHORT_COMMIT"
  PREVIOUS_TAG="vwgm-mysql:rollback-$SHORT_COMMIT"
  TASK_ROOT="/srv/vwgm/mysql-974-security-task-$SHORT_COMMIT"
  TEST_DATA="$TASK_ROOT/data"
  TEST_DUMP="$TASK_ROOT/meijendel.sql.gz"

  [[ -d "$LOCK" ]] || fail "gedeelde productielock ontbreekt"
  if [[ -e /etc/vwgm/vps-queue-required || -L /etc/vwgm/vps-queue-required ]]; then
    [[ "${6:-}" =~ ^[a-f0-9]{64}$ && "${7:-}" =~ ^[0-9]+$ ]] || fail "hashgebonden beheerd akkoord of monitorslot ontbreekt"
    /usr/bin/python3 -IB /usr/local/libexec/vwgm-admin/vps-queue.py require-active beveiligingsonderhoud "$6"
    MONITOR_FD="$7"
    [[ "$(readlink "/proc/$$/fd/$MONITOR_FD")" == /var/lib/vwgm-security-monitor/monitor.lock ]] || fail "verkeerd monitorslot"
    flock -n -x "$MONITOR_FD" || fail "monitorslot niet gehouden"
  fi
  [[ -f "$MYSQL_ENV" ]] || fail "MySQL-env ontbreekt"
  [[ "$(cat "$STATE_FILE")" == "$EXPECTED_DATA_COMMIT" ]] || fail "Meijendel-datarelease wijzigde vóór onderhoud"
  [[ "$(docker inspect --format '{{.State.Status}}' "$ACTIVE_CONTAINER")" == "running" ]] || fail "actieve MySQL draait niet"
  [[ "$(docker inspect --format '{{.Image}}' "$ACTIVE_CONTAINER")" == "$EXPECTED_OLD_IMAGE" ]] || fail "actieve image veranderde"
  EXPECTED_DATA_MOUNT="$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/var/lib/mysql"}}{{.Source}}{{end}}{{end}}' "$ACTIVE_CONTAINER")"
  [[ -n "$EXPECTED_DATA_MOUNT" && -d "$EXPECTED_DATA_MOUNT" ]] || fail "actieve datamount ontbreekt"
  [[ "$(docker inspect --format '{{.HostConfig.RestartPolicy.Name}}' "$ACTIVE_CONTAINER")" == "unless-stopped" ]] || fail "restartbeleid wijkt af"
  docker port "$ACTIVE_CONTAINER" 3306/tcp | grep -Fxq '127.0.0.1:3307' || fail "poortbinding wijkt af"
  [[ "$(docker exec "$ACTIVE_CONTAINER" id -u mysql)" == 1999 && "$(docker exec "$ACTIVE_CONTAINER" id -g mysql)" == 1999 ]] || fail "MySQL UID/GID wijkt af"
  wait_mysql "$ACTIVE_CONTAINER" || fail "actieve MySQL werd niet gereed"

  if [[ "$finalize_only" == 1 ]]; then
    [[ -f "$MAINT_STATE_FILE" ]] || fail "gebonden MySQL-onderhoudsstatus ontbreekt"
    local state_line state_source state_data state_active state_rollback_container state_rollback_image state_rollback_tag state_mount
    state_line="$(maintenance_state_line "$MAINT_STATE_FILE")"
    IFS='|' read -r state_source state_data state_active state_rollback_container state_rollback_image state_rollback_tag state_mount <<< "$state_line"
    [[ "$state_data" == "$EXPECTED_DATA_COMMIT" ]] || fail "onderhoudsstatus hoort bij een andere datarelease"
    [[ "$state_active" == "$EXPECTED_OLD_IMAGE" ]] || fail "onderhoudsstatus hoort bij een andere actieve image"
    [[ "$state_mount" == "$EXPECTED_DATA_MOUNT" ]] || fail "onderhoudsstatus hoort bij een andere datamount"
    SOURCE_COMMIT="$state_source"
    PREVIOUS_CONTAINER="$state_rollback_container"
    EXPECTED_ROLLBACK_IMAGE="$state_rollback_image"
    PREVIOUS_TAG="$state_rollback_tag"
    finalize_current
    return 0
  fi

  [[ ! -e "$MAINT_STATE_FILE" ]] || fail "eerdere MySQL-onderhoudsstatus vereist eerst finalisatie of beoordeling"
  ensure_no_maintenance_artifacts \
    "$(docker ps -a --format '{{.Names}}')" \
    "$(docker images --format '{{.Repository}}:{{.Tag}}')"
  [[ ! -e "$TASK_ROOT" ]] || fail "taakmap bestaat al"
  ! docker inspect "$PREVIOUS_CONTAINER" >/dev/null 2>&1 || fail "rollbackcontainer bestaat al"
  ! docker inspect "$CANDIDATE_CONTAINER" >/dev/null 2>&1 || fail "kandidaatcontainer bestaat al"
  ! docker image inspect "$CANDIDATE_TAG" >/dev/null 2>&1 || fail "kandidaattag bestaat al"

  umask 077
  mkdir -m 0700 "$TASK_ROOT"
  trap rollback_or_cleanup EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM
  trap 'exit 129' HUP
  echo "== Verse herstelback-up vóór imagewisseling =="
  create_backup > "$TASK_ROOT/pre-backup.json"
  validate_backup
  grep -Fq "$EXPECTED_OLD_IMAGE" "$BACKUP_DIR/vwg-m-baremetal-latest-manifest.json" || fail "oude actieve image ontbreekt in back-upmanifest"

  echo "== Verse no-cache MySQL 9.7.4-kandidaat =="
  docker buildx build --builder default --platform linux/amd64 --pull --no-cache --load \
    --file "$stage/Dockerfile.9.7.4" --tag "$CANDIDATE_TAG" "$stage"
  CANDIDATE_ID="$(docker image inspect --format '{{.Id}}' "$CANDIDATE_TAG")"
  [[ "$CANDIDATE_ID" =~ ^sha256:[0-9a-f]{64}$ && "$CANDIDATE_ID" != "$EXPECTED_OLD_IMAGE" ]] || fail "kandidaat-ID ontbreekt of is niet nieuw"
  [[ "$(docker image inspect --format '{{.Os}}/{{.Architecture}}' "$CANDIDATE_ID")" == linux/amd64 ]] || fail "kandidaatarchitectuur wijkt af"
  docker run --rm --network none --entrypoint sh "$CANDIDATE_ID" -c \
    'test "$(id -u mysql)" -eq 1999 && test "$(id -g mysql)" -eq 1999 && mysql --version | grep -Fq "Ver 9.7.4 " && gosu --version'
  require_candidate_packages "$CANDIDATE_ID"
  scan_candidate "$CANDIDATE_TAG"

  echo "== Logische proefimport en volledige 9.7.4→9.7.4-validatie =="
  mysql_database="$(docker exec "$ACTIVE_CONTAINER" printenv MYSQL_DATABASE)"
  [[ "$mysql_database" =~ ^[A-Za-z0-9_]+$ ]] || fail "onveilige MySQL-databasenaam"
  docker_mysql_root "$ACTIVE_CONTAINER" mysqldump \
    --single-transaction --routines --triggers --events --hex-blob \
    --set-gtid-purged=OFF --no-tablespaces "$mysql_database" \
    | gzip -c > "$TEST_DUMP"
  gzip -t "$TEST_DUMP"
  install -d -o 1999 -g 1999 -m 0700 "$TEST_DATA"
  TEST_CONTAINER_ID="$(docker run -d --name "$CANDIDATE_CONTAINER" --restart no --network none --memory 1536m --cpus 1 \
    --env-file "$MYSQL_ENV" -v "$TEST_DATA:/var/lib/mysql" "$CANDIDATE_ID" \
    --local-infile=0 --mysqlx=0 --binlog-expire-logs-seconds=259200 --innodb-redo-log-capacity=536870912)"
  [[ "$TEST_CONTAINER_ID" =~ ^[a-f0-9]{64}$ ]] || fail "proefcontainer-ID ontbreekt"
  wait_mysql "$CANDIDATE_CONTAINER" || fail "proefcontainer werd niet gereed"
  gzip -dc "$TEST_DUMP" | docker_mysql_root "$CANDIDATE_CONTAINER" mysql "$mysql_database"
  mysql_user="$(docker exec "$CANDIDATE_CONTAINER" printenv MYSQL_USER)"
  [[ "$mysql_user" =~ ^[A-Za-z0-9_]+$ ]] || fail "onveilige MySQL-gebruikersnaam"
  docker_mysql_root "$CANDIDATE_CONTAINER" mysql <<SQL
REVOKE ALL PRIVILEGES, GRANT OPTION FROM '$mysql_user'@'%';
GRANT SELECT ON \`$mysql_database\`.* TO '$mysql_user'@'%';
SQL
  bash "$stage/validate-mysql" "$ACTIVE_CONTAINER" "$CANDIDATE_CONTAINER" 1999 1999 9.7.4 9.7.4
  [[ "$(docker inspect --format '{{.Id}}' "$CANDIDATE_CONTAINER")" == "$TEST_CONTAINER_ID" ]] || fail "proefcontainer-ID gewijzigd"
  docker rm -f "$TEST_CONTAINER_ID" >/dev/null
  rm -rf -- "$TEST_DATA" "$TEST_DUMP"

  echo "== Gecontroleerde imagewisseling met automatische rollback =="
  ORIGINAL_CONTAINER_ID="$(docker inspect --format '{{.Id}}' "$ACTIVE_CONTAINER")"
  docker inspect "$ACTIVE_CONTAINER" > "$TASK_ROOT/original-container.json"
  SWITCH_STARTED=1
  docker stop "$ACTIVE_CONTAINER" >/dev/null
  docker rename "$ACTIVE_CONTAINER" "$PREVIOUS_CONTAINER"
  docker update --restart=no "$PREVIOUS_CONTAINER" >/dev/null
  docker tag "$EXPECTED_OLD_IMAGE" "$PREVIOUS_TAG"
  docker tag "$CANDIDATE_ID" "$CANONICAL_TAG"
  docker image rm "$CANDIDATE_TAG" >/dev/null
  if [[ -f "$stage/image_maintenance_runtime.py" ]]; then
    # The managed route preserves the exact running container configuration.
    NEW_CONTAINER_ID="$(python3 -IB - "$stage" "$TASK_ROOT/original-container.json" "$CANDIDATE_ID" "$ACTIVE_CONTAINER" <<'PYTHON'
import json,sys
sys.path.insert(0,sys.argv[1])
import image_maintenance_runtime as runtime
old=json.load(open(sys.argv[2]))[0]
print(runtime.create(sys.argv[4],runtime.clone_configuration(old,sys.argv[3])),flush=True)
PYTHON
)"
    [[ "$NEW_CONTAINER_ID" =~ ^[a-f0-9]{64}$ ]] || fail "nieuwe container-ID ontbreekt"
    docker start "$NEW_CONTAINER_ID" >/dev/null
  else
    NEW_CONTAINER_ID="$(docker run -d --name "$ACTIVE_CONTAINER" --restart unless-stopped \
      --env-file "$MYSQL_ENV" -p 127.0.0.1:3307:3306 \
      -v "$EXPECTED_DATA_MOUNT:/var/lib/mysql" "$CANDIDATE_ID" \
      --local-infile=0 --mysqlx=0 --binlog-expire-logs-seconds=259200 --innodb-redo-log-capacity=536870912)"
  fi
  wait_mysql "$ACTIVE_CONTAINER" || fail "nieuwe actieve MySQL werd niet gereed"
  [[ "$(docker inspect --format '{{.Id}}|{{.Image}}' "$ACTIVE_CONTAINER")" == "$NEW_CONTAINER_ID|$CANDIDATE_ID" ]] || fail "actieve container of image wijkt af"
  [[ "$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/var/lib/mysql"}}{{.Source}}{{end}}{{end}}' "$ACTIVE_CONTAINER")" == "$EXPECTED_DATA_MOUNT" ]] || fail "actieve datamount wijkt af"
  if [[ -f "$stage/image_maintenance_runtime.py" ]]; then
    python3 -IB - "$stage" "$TASK_ROOT/original-container.json" "$CANDIDATE_ID" "$ACTIVE_CONTAINER" <<'PYTHON'
import json,sys
sys.path.insert(0,sys.argv[1])
import image_maintenance_runtime as runtime
runtime.runtime_equal(runtime.container(sys.argv[4]),json.load(open(sys.argv[2]))[0],
                      same_id=False,image=sys.argv[3])
PYTHON
  fi
  /usr/local/libexec/vwgm-admin/check-caddy-mysql-isolation
  smoke_status publieke-home www.vwg-m.nl /welkom/index.asp 200
  smoke_status mysql-soortpagina www.vwg-m.nl '/soorten/vogel.asp?id=90' 200
  smoke_status leden-afgeschermd www.vwg-m.nl /leden/member-auth 401
  smoke_status shiny-afgeschermd www.vwg-m.nl /shiny_meijendel/ 401
  smoke_status app-redirect app.vwg-m.nl '/welkom/index.asp?bron=app' 308
  smoke_status hoofddomein-redirect vwg-m.nl /welkom/index.asp 301

  scan_active_with_rollback "$PREVIOUS_CONTAINER"
  write_maintenance_state
  create_backup > "$TASK_ROOT/post-backup.json"
  validate_backup
  grep -Fq "$CANDIDATE_ID" "$BACKUP_DIR/vwg-m-baremetal-latest-manifest.json" || fail "definitieve back-up mist nieuwe image"
  grep -Fq "$EXPECTED_OLD_IMAGE" "$BACKUP_DIR/vwg-m-baremetal-latest-manifest.json" || fail "definitieve back-up mist rollbackimage"
  [[ "$(cat "$STATE_FILE")" == "$EXPECTED_DATA_COMMIT" ]] || fail "Meijendel-datarelease wijzigde tijdens onderhoud"
  validate_image_inventory "$PREVIOUS_TAG"
  rm -rf -- "$TASK_ROOT"
  SUCCESS=1
  printf 'GROEN|mysql-974-security-rebuild|rollback=behouden|image=%s|rollback_image=%s|mysql=9.7.4|uid=1999|high=0|critical=0|data_commit=%s\n' \
    "$CANDIDATE_ID" "$EXPECTED_OLD_IMAGE" "$EXPECTED_DATA_COMMIT"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  main "$@"
fi
