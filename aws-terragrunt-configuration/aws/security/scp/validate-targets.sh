#!/usr/bin/env bash
set -eu
if [[ ! ${SCP_ROOT:-} =~ ^r-[a-z0-9]{4,32}$ ]]; then
  echo "Set SCP_ROOT to the approved Organizations root ID" >&2
  exit 1
fi
for name in SCP_OU_DEV_INFRA SCP_OU_DEV_WORKLOADS SCP_OU_PROD_INFRA SCP_OU_STG; do
  if [[ ! ${!name:-} =~ ^ou-[a-z0-9]{4,32}-[a-z0-9]{8,32}$ ]]; then
    echo "Missing or invalid OU binding $name" >&2
    exit 1
  fi
done
