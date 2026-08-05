#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
REASONIX_DIR=${REASONIX_DIR:-"$HOME/.reasonix"}
SOURCE_HOME=$(CDPATH= cd -- "$REASONIX_DIR/.." && pwd)

mkdir -p "$REPO_ROOT/memory/global" "$REPO_ROOT/skills" "$REPO_ROOT/agent-prompts" "$REPO_ROOT/config"

rsync -a --delete "$REASONIX_DIR/memory/global/" "$REPO_ROOT/memory/global/"
rsync -aL --delete \
  --exclude node_modules \
  --exclude .git \
  --exclude .pio \
  --exclude .venv \
  --exclude __pycache__ \
  --exclude build \
  --exclude dist \
  --exclude target \
  "$REASONIX_DIR/skills/" "$REPO_ROOT/skills/"
rsync -a --delete "$REASONIX_DIR/agent-prompts/" "$REPO_ROOT/agent-prompts/"

perl -pe '
  s/((?:api[_-]?key|token|secret|password|authorization|verification_token|VISION_API_KEY)\s*=\s*)"[^"]*"/${1}"__REDACTED__"/ig;
  s/((?:account_id|remote_id|session_id|created_at|updated_at)\s*=\s*)"[^"]*"/${1}"__REDACTED__"/ig;
  s/((?:weixin_users|users)\s*=\s*)\[[^\]]*\]/${1}["__REDACTED__"]/ig;
' "$REASONIX_DIR/config.toml" > "$REPO_ROOT/config/config.toml"

reasonix mcp list > "$REPO_ROOT/config/mcp-list.txt"

# Replace machine-specific paths and project identifiers in every exported text file.
find "$REPO_ROOT/memory" "$REPO_ROOT/skills" "$REPO_ROOT/agent-prompts" "$REPO_ROOT/config" \
  -type f -print0 \
  | SOURCE_HOME="$SOURCE_HOME" xargs -0 perl -pi -e '
      s/\Q$ENV{SOURCE_HOME}\E/__HOME__/g;
      s/^id:\s*legacy-[A-Za-z0-9_-]+$/id: __REDACTED__/g;
      s/^((?:created_at|updated_at):\s*)"[^"]*"$/${1}"__REDACTED__"/g;
      s/(UUID\s+`)\w+(`)/${1}__REDACTED__${2}/g;
    '

(
  cd "$REPO_ROOT"
  find memory skills agent-prompts config -type f -print0 \
    | sort -z \
    | xargs -0 shasum -a 256 > MANIFEST.sha256
)

echo "Reasonix backup exported to $REPO_ROOT"
