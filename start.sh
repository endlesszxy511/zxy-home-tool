#!/bin/bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
PID_FILE="$PROJECT_DIR/.pids"

mkdir -p "$PID_FILE"

# 检查端口占用
check_port() {
  if lsof -ti:"$1" >/dev/null 2>&1; then
    echo "[!] 端口 $1 已被占用，请先运行 ./stop.sh 或手动关闭"
    exit 1
  fi
}

check_port 8000
check_port 5173

echo "========================================="
echo "  🏠 家庭管理工具 - 启动"
echo "========================================="

# 启动后端
echo ""
echo "[1/2] 启动后端 (FastAPI) ..."
cd "$BACKEND_DIR"
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > "$PID_FILE/backend.log" 2>&1 &
echo $! > "$PID_FILE/backend.pid"
echo "  ✅ 后端已启动: http://localhost:8000"
echo "  📖 API 文档:    http://localhost:8000/docs"

# 启动前端
echo ""
echo "[2/2] 启动前端 (Vite) ..."
cd "$FRONTEND_DIR"
npm run dev > "$PID_FILE/frontend.log" 2>&1 &
echo $! > "$PID_FILE/frontend.pid"
echo "  ✅ 前端已启动: http://localhost:5173"

# 等待服务就绪
sleep 3

echo ""
echo "========================================="
echo "  🚀 全部启动完成！"
echo ""
echo "  前端地址:  http://localhost:5173"
echo "  后端地址:  http://localhost:8000"
echo "  API 文档:  http://localhost:8000/docs"
echo ""
echo "  日志目录:  $PID_FILE/"
echo "  停止服务:  ./stop.sh"
echo "========================================="
