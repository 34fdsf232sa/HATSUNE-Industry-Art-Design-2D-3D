<#
.SYNOPSIS
    Idempotently sync RoboMaster x GSR local MCP servers (`photoshop` and `merch-tools`)
    into Antigravity, Claude Code (.claude.json), and Codex (.codex/config.toml).

.DESCRIPTION
    - Always creates a timestamped backup before modifying any existing config file.
    - Strictly preserves existing MCP entries such as `magpie` and `node_repl`.
    - Validates resulting JSON / TOML syntax via Python 3.14 (`json` / `tomllib`) before writing.
    - Supports -DryRun to preview actions without modifying files.

.EXAMPLE
    .\sync_mcp_clients.ps1 -Target All -DryRun
    .\sync_mcp_clients.ps1 -Target Claude
    .\sync_mcp_clients.ps1 -Target Codex
    .\sync_mcp_clients.ps1 -Target All
#>

[CmdletBinding()]
param(
    [ValidateSet("All", "Antigravity", "Claude", "Codex")]
    [string]$Target = "All",

    [switch]$DryRun,

    [string]$PythonExe = "C:\Python314\python.exe",
    [string]$PhotoshopServer = "C:\Users\Administrator\.gemini\mcp-servers\photoshop-mcp\server.py",
    [string]$MerchToolsServer = "C:\Users\Administrator\.gemini\mcp-servers\merch-tools-mcp\server.py"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Verify prerequisites
foreach ($path in @($PythonExe, $PhotoshopServer, $MerchToolsServer)) {
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Required path does not exist: $path"
    }
}

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

function New-TimestampedBackup {
    param([string]$FilePath)
    if (Test-Path -LiteralPath $FilePath) {
        $backupPath = "$FilePath.bak.$Timestamp"
        if ($DryRun) {
            Write-Host "[DryRun] Would back up $FilePath -> $backupPath" -ForegroundColor Yellow
        } else {
            Copy-Item -LiteralPath $FilePath -Destination $backupPath -Force
            Write-Host "[Backup] Created $backupPath" -ForegroundColor DarkGray
        }
    }
}

function Sync-JsonMcpConfig {
    param(
        [string]$ConfigPath,
        [string]$ClientLabel,
        [bool]$IncludeTypeStdio
    )

    if (-not (Test-Path -LiteralPath $ConfigPath)) {
        Write-Warning "[$ClientLabel] Config file not found at $ConfigPath — skipping."
        return
    }

    New-TimestampedBackup -FilePath $ConfigPath

    $pyScript = @'
import json, pathlib, sys

cfg_path = pathlib.Path(sys.argv[1])
py_exe = sys.argv[2]
ps_srv = sys.argv[3]
mt_srv = sys.argv[4]
include_type = sys.argv[5] == "1"
dry_run = sys.argv[6] == "1"

data = json.loads(cfg_path.read_text(encoding="utf-8"))
if not isinstance(data, dict):
    raise RuntimeError(f"Expected JSON object in {cfg_path}")

servers = data.setdefault("mcpServers", {})
if not isinstance(servers, dict):
    raise RuntimeError(f"Expected mcpServers object in {cfg_path}")

def make_entry(script_path):
    entry = {"command": py_exe, "args": [script_path]}
    if include_type:
        entry = {"type": "stdio", "command": py_exe, "args": [script_path], "env": {}}
    return entry

desired = {
    "photoshop": make_entry(ps_srv),
    "merch-tools": make_entry(mt_srv),
}

changed = False
for name, val in desired.items():
    if servers.get(name) != val:
        servers[name] = val
        changed = True

rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
# Validate JSON round-trip
json.loads(rendered)

if dry_run:
    print(f"[DryRun] {cfg_path}: changed={changed}, mcpServers keys={list(servers.keys())}")
else:
    if changed:
        cfg_path.write_text(rendered, encoding="utf-8")
        print(f"[Updated] {cfg_path}: mcpServers keys={list(servers.keys())}")
    else:
        print(f"[Unchanged] {cfg_path}: already up to date (keys={list(servers.keys())})")
'@

    $incFlag = if ($IncludeTypeStdio) { "1" } else { "0" }
    $dryFlag = if ($DryRun) { "1" } else { "0" }
    $pyScript | & $PythonExe - $ConfigPath $PythonExe $PhotoshopServer $MerchToolsServer $incFlag $dryFlag
    if ($LASTEXITCODE -ne 0) {
        throw "[$ClientLabel] Failed to sync $ConfigPath"
    }
}

function Sync-CodexTomlConfig {
    param([string]$ConfigPath)

    if (-not (Test-Path -LiteralPath $ConfigPath)) {
        Write-Warning "[Codex] Config file not found at $ConfigPath — skipping."
        return
    }

    New-TimestampedBackup -FilePath $ConfigPath

    $pyScript = @'
import pathlib, re, sys, tomllib

cfg_path = pathlib.Path(sys.argv[1])
py_exe = sys.argv[2]
ps_srv = sys.argv[3]
mt_srv = sys.argv[4]
dry_run = sys.argv[5] == "1"

original = cfg_path.read_text(encoding="utf-8")
# Validate original TOML first
tomllib.loads(original)

def toml_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')

def upsert_table(text: str, table_name: str, body_lines: list[str]) -> str:
    header = f"[{table_name}]"
    block = header + "\n" + "\n".join(body_lines) + "\n"
    # Match existing [table_name] section up to next [section] or EOF
    pattern = re.compile(
        rf"(?ms)^\[{re.escape(table_name)}\][^\n]*\n.*?(?=^\[|\Z)"
    )
    if pattern.search(text):
        return pattern.sub(block + "\n", text, count=1)
    sep = "\n\n" if (text and not text.endswith("\n\n")) else ("" if text.endswith("\n") else "\n")
    return text.rstrip() + sep + block

updated = original
updated = upsert_table(
    updated,
    "mcp_servers.photoshop",
    [
        f'command = "{toml_escape(py_exe)}"',
        f'args = ["{toml_escape(ps_srv)}"]',
    ],
)
updated = upsert_table(
    updated,
    "mcp_servers.merch-tools",
    [
        f'command = "{toml_escape(py_exe)}"',
        f'args = ["{toml_escape(mt_srv)}"]',
    ],
)

# Validate updated TOML strictly before writing
parsed = tomllib.loads(updated)
mcp_keys = list(parsed.get("mcp_servers", {}).keys())
assert "photoshop" in mcp_keys and "merch-tools" in mcp_keys

changed = (updated != original)
if dry_run:
    print(f"[DryRun] {cfg_path}: changed={changed}, mcp_servers keys={mcp_keys}")
else:
    if changed:
        cfg_path.write_text(updated, encoding="utf-8")
        print(f"[Updated] {cfg_path}: mcp_servers keys={mcp_keys}")
    else:
        print(f"[Unchanged] {cfg_path}: already up to date (keys={mcp_keys})")
'@

    $dryFlag = if ($DryRun) { "1" } else { "0" }
    $pyScript | & $PythonExe - $ConfigPath $PythonExe $PhotoshopServer $MerchToolsServer $dryFlag
    if ($LASTEXITCODE -ne 0) {
        throw "[Codex] Failed to sync $ConfigPath"
    }
}

Write-Host "=== RoboMaster x GSR MCP Client Sync (Target=$Target, DryRun=$DryRun) ===" -ForegroundColor Cyan

if ($Target -in @("All", "Antigravity")) {
    Sync-JsonMcpConfig -ConfigPath "C:\Users\Administrator\.gemini\config\mcp_config.json" -ClientLabel "Antigravity" -IncludeTypeStdio:$false
}

if ($Target -in @("All", "Claude")) {
    Sync-JsonMcpConfig -ConfigPath "C:\Users\Administrator\.claude.json" -ClientLabel "Claude Code" -IncludeTypeStdio:$true
}

if ($Target -in @("All", "Codex")) {
    Sync-CodexTomlConfig -ConfigPath "C:\Users\Administrator\.codex\config.toml"
}

Write-Host "=== Done ===" -ForegroundColor Green
