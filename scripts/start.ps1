$ErrorActionPreference = "Stop"

function Start-IfNotRunning($name, $command, $workingDir) {
  $existing = Get-Process -Name $name -ErrorAction SilentlyContinue
  if ($null -ne $existing) {
    return
  }
  Start-Process -FilePath "powershell" -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", $command -WorkingDirectory $workingDir
}

Write-Host "[1/4] 启动 Milvus (docker compose)..."
docker compose up -d

Write-Host "[2/4] 同步 Python 依赖 (uv sync)..."
uv sync

Write-Host "[3/4] 启动 Embedding 微服务 (8001)..."
Start-IfNotRunning "uvicorn" "uv run uvicorn embedding_service.app:app --host 127.0.0.1 --port 8001" "$PSScriptRoot\.."

Write-Host "[4/4] 启动后端 API (8000)..."
Start-IfNotRunning "uvicorn" "uv run uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload" "$PSScriptRoot\.."

Write-Host "完成。后端: http://127.0.0.1:8000/docs  Embedding: http://127.0.0.1:8001/meta  Attu: http://127.0.0.1:3000"

