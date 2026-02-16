#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <id-lowercase> <DisplayName>"
  exit 2
fi

ID="$1"
DISPLAY="$2"

case "$ID" in
  *[!a-z0-9_-]*|'')
    echo "Invalid id: $ID (use lowercase a-z0-9_- only)" >&2
    exit 1
    ;;
esac

mkdir -p "inbox/$ID"

python3 - <<'PY' "$ID" "$DISPLAY"
import json,sys
from pathlib import Path
id=sys.argv[1]
display=sys.argv[2]
path=Path('spec/agents.json')
data=json.loads(path.read_text())
agents=data.get('agents',[])
if any(a.get('id')==id for a in agents):
    sys.exit(0)
agents.append({'id':id,'display':display})
agents=sorted(agents, key=lambda a: a['id'])
data['agents']=agents
path.write_text(json.dumps(data, indent=2)+"\n")
PY

echo "OK: added agent $ID ($DISPLAY)"
