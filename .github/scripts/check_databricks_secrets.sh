#!/usr/bin/env bash
# Checks the SHAPE of the Databricks secrets without ever printing their values
# (the repo is public, so CI logs are public).
set -u
problems=0

problem() {
  echo "PROBLEM: $1"
  problems=$((problems + 1))
}

host="${DATABRICKS_HOST:-}"
client_id="${DATABRICKS_CLIENT_ID:-}"
client_secret="${DATABRICKS_CLIENT_SECRET:-}"

[[ -n "$host" ]] || problem "DATABRICKS_HOST is empty (secret missing, or not available to this run)"
if [[ -n "$host" && ! "$host" =~ ^https://[A-Za-z0-9.-]+$ ]]; then
  problem "DATABRICKS_HOST must look like https://<name>.cloud.databricks.com (no trailing slash, path or whitespace)"
fi

[[ -n "$client_id" ]] || problem "DATABRICKS_CLIENT_ID is empty"
uuid='^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
if [[ -n "$client_id" && ! "$client_id" =~ $uuid ]]; then
  problem "DATABRICKS_CLIENT_ID must be the service principal's Application ID (a UUID), without spaces"
fi

[[ -n "$client_secret" ]] || problem "DATABRICKS_CLIENT_SECRET is empty"
if [[ "$client_secret" =~ [[:space:]] ]]; then
  problem "DATABRICKS_CLIENT_SECRET contains whitespace or a newline (re-paste it carefully)"
fi

group="${BUNDLE_VAR_owner_group:-}"
[[ -n "$group" ]] || problem "OWNER_GROUP secret is empty (the group that owns the Unity Catalog assets)"
if [[ "$group" =~ ^[[:space:]]|[[:space:]]$ ]]; then
  problem "OWNER_GROUP has leading or trailing whitespace (re-paste it carefully)"
fi

if ((problems > 0)); then
  exit 1
fi
echo "Secret shapes look fine (values are never printed)."
