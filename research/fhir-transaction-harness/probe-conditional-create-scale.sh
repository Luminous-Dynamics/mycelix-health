#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Controlled conditional-create scale curve for pinned HAPI R4 + PostgreSQL.

set -euo pipefail
FHIR_BASE_URL="${FHIR_BASE_URL:-http://127.0.0.1:8080/fhir}"
COMPOSE_FILE="${COMPOSE_FILE:-research/fhir-transaction-harness/compose.yaml}"
ARTIFACT_DIR="${ARTIFACT_DIR:-./artifacts/fhir-scale-$(date -u +%Y%m%dT%H%M%SZ)}"
SIZES="${CONDITIONAL_CREATE_SIZES:-128,512,1024}"
BATCH_SIZE="${CONDITIONAL_CREATE_BATCH_SIZE:-32}"
SYSTEM="urn:mycelix:qualification:synthetic"
printf 'scale configuration: sizes=%s batch_size=%s fhir_base=%s\n' "$SIZES" "$BATCH_SIZE" "$FHIR_BASE_URL"
RUN_ID="$(date -u +%s)-$RANDOM-$RANDOM"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$ARTIFACT_DIR"

for tool in curl jq sha256sum sort sed docker; do
  command -v "$tool" >/dev/null 2>&1 || { echo "missing $tool" >&2; exit 2; }
done
[[ "$BATCH_SIZE" =~ ^[0-9]+$ ]] && ((BATCH_SIZE >= 1 && BATCH_SIZE <= 256)) || exit 2

curl -fsS -H 'Accept: application/fhir+json' "$FHIR_BASE_URL/metadata" > "$WORK/capability.json"
jq -e '.resourceType=="CapabilityStatement" and .fhirVersion=="4.0.1"
  and ([.rest[]? | select(.mode=="server") | .resource[]?
        | select(.type=="Patient" and .conditionalCreate==true)] | length>0)' \
  "$WORK/capability.json" >/dev/null
CAP_SHA="$(sha256sum "$WORK/capability.json" | cut -d' ' -f1)"
SCRIPT_SHA="$(sha256sum "$BASH_SOURCE" | cut -d' ' -f1)"
COMPOSE_SHA="$(sha256sum "$COMPOSE_FILE" | cut -d' ' -f1)"
docker compose -f "$COMPOSE_FILE" images --format json | jq -S . > "$WORK/runtime-images.json"
RUNTIME_IMAGES_SHA="$(sha256sum "$WORK/runtime-images.json" | cut -d' ' -f1)"
docker compose -f "$COMPOSE_FILE" exec -T \
  -e PGPASSWORD=local-test-only-not-a-secret postgres \
  psql -X -qAt -v ON_ERROR_STOP=1 -U hapi_test -d hapi -c 'SELECT version();' \
  > "$WORK/postgres-version.txt"
POSTGRES_VERSION_SHA="$(sha256sum "$WORK/postgres-version.txt" | cut -d' ' -f1)"
cp "$WORK/capability.json" "$ARTIFACT_DIR/capability-statement.json"
cp "$WORK/runtime-images.json" "$ARTIFACT_DIR/runtime-images.json"
cp "$WORK/postgres-version.txt" "$ARTIFACT_DIR/postgres-version.txt"

for size in $(printf '%s' "$SIZES" | tr ',' ' '); do
  [[ "$size" =~ ^[0-9]+$ ]] && ((size >= 2 && size <= 10000)) || {
    echo "size must be 2..10000: $size" >&2; exit 2;
  }
  DIR="$WORK/$size"; OUT="$ARTIFACT_DIR/scale-$size"
  mkdir -p "$DIR" "$OUT"
  VALUE="scale-$RUN_ID-$size"
  jq -n --arg system "$SYSTEM" --arg value "$VALUE" --arg run "$RUN_ID" \
    '{resourceType:"Patient",active:true,identifier:[{system:$system,value:$value}],
      name:[{family:"MycelixConditionalCreateScale",given:[$run]}]}' > "$DIR/request.json"
  cp "$DIR/request.json" "$OUT/request.json"

  # Fixed waves cap simultaneous requests; every raw body/status/time is retained.
  for n in $(seq 1 "$size"); do
    (
      curl --silent --show-error -X POST \
        -H "If-None-Exist: identifier=$SYSTEM|$VALUE" \
        -H 'Content-Type: application/fhir+json' -H 'Accept: application/fhir+json' \
        --data-binary @"$DIR/request.json" \
        --output "$DIR/body-$n.json" \
        --write-out '%{http_code}\t%{time_total}\n' "$FHIR_BASE_URL/Patient" \
        > "$DIR/meta-$n.tsv" || printf '000\t0\n' > "$DIR/meta-$n.tsv"
    ) &
    if ((n % BATCH_SIZE == 0)); then wait; fi
  done
  wait

  : > "$OUT/attempts.tsv"
  : > "$DIR/latencies.txt"
  created=0; existing=0; conflicts=0; other=0; patient_id=""
  for n in $(seq 1 "$size"); do
    IFS=$'\t' read -r status elapsed < "$DIR/meta-$n.tsv"
    printf '%s\t%s\t%s\n' "$n" "$status" "$elapsed" >> "$OUT/attempts.tsv"
    printf '%s\n' "$elapsed" >> "$DIR/latencies.txt"
    case "$status" in
      201)
        created=$((created+1))
        id="$(jq -r 'select(.resourceType=="Patient") | .id // empty' "$DIR/body-$n.json")"
        [[ -n "$id" ]] || { echo "201 missing resource ID" >&2; exit 1; }
        [[ -z "$patient_id" || "$patient_id" == "$id" ]] || { echo "multiple creator IDs" >&2; exit 1; }
        patient_id="$id"
        ;;
      200) existing=$((existing+1)) ;;
      409) conflicts=$((conflicts+1)) ;;
      *) other=$((other+1)) ;;
    esac
  done
  [[ "$created" -eq 1 && "$other" -eq 0 && -n "$patient_id" ]] || {
    echo "load=$size invalid first-attempt status distribution" >&2; exit 1;
  }

  recovered=0
  for n in $(seq 1 "$size"); do
    IFS=$'\t' read -r status elapsed < "$DIR/meta-$n.tsv"
    case "$status" in
      200|201)
        id="$(jq -r 'select(.resourceType=="Patient") | .id // empty' "$DIR/body-$n.json")"
        [[ "$id" == "$patient_id" ]] || { echo "successful attempt returned wrong Patient ID" >&2; exit 1; }
        ;;
      409)
        jq -e '.resourceType=="OperationOutcome"
          and ([.issue[]? | (.diagnostics // "") | contains("hfj_res_search_url_pkey")] | any)' \
          "$DIR/body-$n.json" >/dev/null || { echo "unknown 409; no retry" >&2; exit 1; }
        retry="$(curl --silent --show-error -X POST \
          -H "If-None-Exist: identifier=$SYSTEM|$VALUE" \
          -H 'Content-Type: application/fhir+json' -H 'Accept: application/fhir+json' \
          --data-binary @"$DIR/request.json" \
          --output "$OUT/retry-$n.json" --write-out '%{http_code}' "$FHIR_BASE_URL/Patient")"
        retry_id="$(jq -r '.id // empty' "$OUT/retry-$n.json")"
        [[ "$retry" == "200" && "$retry_id" == "$patient_id" ]] || {
          echo "known 409 did not recover to same ID" >&2; exit 1;
        }
        recovered=$((recovered+1))
        ;;
    esac
    cp "$DIR/body-$n.json" "$OUT/response-$n.json"
  done
  [[ "$recovered" -eq "$conflicts" ]] || { echo "unrecovered 409" >&2; exit 1; }

  count="$(curl -fsS -G "$FHIR_BASE_URL/Patient" -H 'Accept: application/fhir+json' \
    --data-urlencode '_count=10' --data-urlencode "identifier=$SYSTEM|$VALUE" | jq -r '.total // 0')"
  [[ "$count" == "1" ]] || { echo "final FHIR cardinality != 1" >&2; exit 1; }

  docker compose -f "$COMPOSE_FILE" exec -T \
    -e PGPASSWORD=local-observer-only-not-a-secret postgres \
    psql -X -qAt -v ON_ERROR_STOP=1 -U hapi_observer -d hapi \
      -v sys="$SYSTEM" -v val="$VALUE" <<'SQL' > "$OUT/postgres-observation.json"
SELECT jsonb_build_object(
 'role',current_user,
 'read_only',current_setting('transaction_read_only')::boolean,
 'superuser',(SELECT rolsuper FROM pg_roles WHERE rolname=current_user),
 'can_create_roles',(SELECT rolcreaterole FROM pg_roles WHERE rolname=current_user),
 'can_insert',has_table_privilege(current_user,'public.hfj_resource','INSERT'),
 'can_update',has_table_privilege(current_user,'public.hfj_resource','UPDATE'),
 'can_delete',has_table_privilege(current_user,'public.hfj_resource','DELETE'),
 'master_rows',(SELECT count(DISTINCT R.RES_ID) FROM HFJ_SPIDX_TOKEN T
   JOIN HFJ_RESOURCE R ON R.RES_ID=T.RES_ID WHERE R.RES_TYPE='Patient'
   AND T.SP_NAME='identifier' AND T.SP_SYSTEM=:'sys' AND T.SP_VALUE=:'val'),
 'history_rows',(SELECT count(*) FROM HFJ_SPIDX_TOKEN T
   JOIN HFJ_RESOURCE R ON R.RES_ID=T.RES_ID JOIN HFJ_RES_VER V ON V.RES_ID=R.RES_ID
   WHERE R.RES_TYPE='Patient' AND T.SP_NAME='identifier'
   AND T.SP_SYSTEM=:'sys' AND T.SP_VALUE=:'val'),
 'current_version',(SELECT max(R.RES_VER) FROM HFJ_SPIDX_TOKEN T
   JOIN HFJ_RESOURCE R ON R.RES_ID=T.RES_ID WHERE R.RES_TYPE='Patient'
   AND T.SP_NAME='identifier' AND T.SP_SYSTEM=:'sys' AND T.SP_VALUE=:'val')
)::text;
SQL
  jq -e '.role=="hapi_observer" and .read_only and (.superuser|not)
    and (.can_create_roles|not) and (.can_insert|not) and (.can_update|not)
    and (.can_delete|not) and .master_rows==1 and .history_rows==1
    and .current_version==1' "$OUT/postgres-observation.json" >/dev/null

  sort -g "$DIR/latencies.txt" > "$DIR/sorted.txt"
  p50_index=$(( (50*size+99)/100 ))
  p95_index=$(( (95*size+99)/100 ))
  p50="$(sed -n "$p50_index"'p' "$DIR/sorted.txt")"
  p95="$(sed -n "$p95_index"'p' "$DIR/sorted.txt")"
  max="$(tail -n 1 "$DIR/sorted.txt")"
  conflict_rate="$(awk -v c="$conflicts" -v n="$size" 'BEGIN{printf "%.8f",c/n}')"
  cp "$DIR/latencies.txt" "$OUT/latencies-seconds.txt"

  jq -n --arg run "$RUN_ID" --arg value "$VALUE" --arg id "$patient_id" \
    --arg cap "$CAP_SHA" --arg script "$SCRIPT_SHA" \
    --arg compose "$COMPOSE_SHA" --arg images "$RUNTIME_IMAGES_SHA" \
    --arg postgres_version "$POSTGRES_VERSION_SHA" \
    --arg p50 "$p50" --arg p95 "$p95" --arg max "$max" --arg rate "$conflict_rate" \
    --argjson size "$size" --argjson created "$created" --argjson existing "$existing" \
    --argjson conflicts "$conflicts" --argjson recovered "$recovered" \
    --argjson other "$other" --argjson count "$count" \
    --slurpfile db "$OUT/postgres-observation.json" \
    '{schema_version:1,run_id:$run,identifier:$value,requested_attempts:$size,
      initial:{created_201:$created,existing_200:$existing,transient_409:$conflicts,other:$other},
      recovered_known_409:$recovered,transient_conflict_rate:($rate|tonumber),
      final_fhir_cardinality:$count,patient_id:$id,
      latency_seconds:{p50:($p50|tonumber),p95:($p95|tonumber),max:($max|tonumber)},
      database_observation:$db[0],capability_statement_sha256:$cap,script_sha256:$script,
      compose_file_sha256:$compose,runtime_images_sha256:$images,
      postgres_version_sha256:$postgres_version}' \
    > "$OUT/summary.json"
  printf 'load=%s 201=%s 200=%s 409=%s p50=%ss p95=%ss max=%ss\n' \
    "$size" "$created" "$existing" "$conflicts" "$p50" "$p95" "$max"
done

jq -s --arg run "$RUN_ID" --arg cap "$CAP_SHA" --arg script "$SCRIPT_SHA" \
  --arg compose "$COMPOSE_SHA" --arg images "$RUNTIME_IMAGES_SHA" \
  --arg postgres_version "$POSTGRES_VERSION_SHA" \
  '{schema_version:1,run_id:$run,capability_statement_sha256:$cap,script_sha256:$script,
    compose_file_sha256:$compose,runtime_images_sha256:$images,
    postgres_version_sha256:$postgres_version,
    scale_results:.,claim_boundary:"synthetic server-local conditional-create; no Mycelix adapter/consent/distributed exactly-once/production qualification"}' \
  "$ARTIFACT_DIR"/scale-*/summary.json > "$ARTIFACT_DIR/conditional-create-scale-curve.json"
echo "Scale curve written to $ARTIFACT_DIR/conditional-create-scale-curve.json"
