#!/bin/bash

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$PROJECT_DIR/.pids"

echo "========================================="
echo "  🏠 家庭管理工具 - 停止"
echo "========================================="

stopped=false

# 通过 PID 文件停止
for service in backend frontend; do
  pid_file="$PID_FILE/${service}.pid"
  if [ -f "$pid_file" ]; then
    pid=$(cat "$pid_file")
    if kill -0 "$pid" 2>/dev/null; then
      kill "$pid" 2>/dev/null
      echo "  ⏹  已停止 ${service} (PID: $pid)"
      stopped=true
    fi
    rm -f "$pid_file"
  fi
done

# 兜底：通过端口停止
for port in 8000 5173; do
  pid=$(lsof -ti:"$port" 2>/dev/null)
  if [ -n "$pid" ]; then
    kill $pid 2>/dev/null
    echo "  ⏹  已停止端口 $port (PID: $pid)"
    stopped=true
  fi
done

if [ "$stopped" = false ]; then
  echo "  ℹ️  没有正在运行的服务"
fi

echo ""
echo "========================================="
echo "  所有服务已停止"
echo "========================================="
