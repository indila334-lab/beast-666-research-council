#!/data/data/com.termux/files/usr/bin/bash
# XiaoZhi cube -> PUBLIC research council, two read-only MCP tools.
# Intended for a Termux terminal on an authorized phone. No secrets saved.
set -euo pipefail

LAB="indila334-lab/beast-666-research-council"
ROOT="${HOME}/.xiaozhi-public-council"
BRIDGE="${ROOT}/official-bridge"
PIN="c537f71d61fd73b47d6c8955b5df6d3721acf4e4"
RAW="https://raw.githubusercontent.com/${LAB}/main/integrations/xiaozhi"

if ! command -v pkg >/dev/null 2>&1; then
  echo "This script is for Android Termux, not the ESP32 and not GitHub Actions."
  exit 2
fi
echo "XIAOZHI_COUNCIL_SETUP=START"
echo "Installing Termux Python, Git and curl if missing..."
pkg install -y python git curl

mkdir -p "$ROOT"
if [[ ! -d "$BRIDGE/.git" ]]; then
  git clone -q https://github.com/78/mcp-calculator.git "$BRIDGE"
fi
git -C "$BRIDGE" fetch -q origin
git -C "$BRIDGE" checkout -q --detach "$PIN"
if [[ "$(git -C "$BRIDGE" rev-parse HEAD)" != "$PIN" ]]; then
  echo "Official XiaoZhi bridge pin mismatch"; exit 1
fi

for name in voice_council.py termux_mcp_server.py; do
  curl -fsSL --connect-timeout 15 --max-time 50 "$RAW/$name" -o "$ROOT/$name"
  test -s "$ROOT/$name"
done

# Bridge uses websockets + dotenv; read-only stdio tool itself needs Python stdlib only.
echo "Installing the two bridge dependencies..."
python -m pip install --disable-pip-version-check --prefer-binary \
  'websockets>=15.0.1,<17' 'python-dotenv>=1.2.1,<2'

# Syntax/loader test before prompting for any credential.
python -m py_compile "$ROOT/voice_council.py" "$ROOT/termux_mcp_server.py" "$BRIDGE/mcp_pipe.py"
cd "$ROOT"
python - <<'PY'
from termux_mcp_server import dispatch
init = dispatch({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                 "params": {"protocolVersion": "2025-03-26"}})
lst = dispatch({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
assert init["result"]["capabilities"]["tools"] is not None
assert len(lst["result"]["tools"]) == 2
print("XIAOZHI_LOCAL_DISCOVERY_TEST=PASS")
PY

echo
echo "Сейчас вставь ПОЛНЫЙ секретный wss:// адрес из XiaoZhi → Кубик → Extensions → MCP Endpoint."
echo "Он НЕ будет отображаться при вводе и НЕ будет сохранён в файл или GitHub."
echo "Не используй ключ, который уже был опубликован в чате: сначала отзови его через XiaoZhi/поддержку и возьми новый."
printf "MCP Endpoint (скрытый ввод): "
IFS= read -r -s MCP_ENDPOINT
printf '\n'
case "$MCP_ENDPOINT" in
  wss://api.xiaozhi.me/mcp/\?token=*) ;;
  *) echo "Некорректный адрес XiaoZhi. Не запускаю подключение."; unset MCP_ENDPOINT; exit 2 ;;
esac
export MCP_ENDPOINT
trap 'unset MCP_ENDPOINT' EXIT

echo "XIAOZHI_MCP_BRIDGE_STARTING=1"
echo "Оставь окно Termux открытым. Ctrl+C останавливает соединение."
cd "$BRIDGE"
python mcp_pipe.py "$ROOT/termux_mcp_server.py"
