#!/bin/bash
set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目目录
PROJECT_DIR="/opt/taobao-crawler"
SERVICE_NAME="taobao-crawler"

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  淘宝类目查询工具 - 一键部署${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

# 检查是否是 root 用户
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}请使用 root 用户运行此脚本${NC}"
    echo -e "使用: sudo $0"
    exit 1
fi

# 检测系统类型
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
else
    echo -e "${RED}无法检测操作系统${NC}"
    exit 1
fi

echo -e "${YELLOW}检测到操作系统: $OS${NC}"
echo ""

# 检查当前目录是否有项目文件
if [ ! -f "app.py" ]; then
    echo -e "${RED}当前目录未找到 app.py，请在项目根目录运行此脚本${NC}"
    exit 1
fi

# 创建项目目录
echo -e "${YELLOW}[1/8] 准备项目目录...${NC}"
if [ ! -d "$PROJECT_DIR" ]; then
    mkdir -p "$PROJECT_DIR"
fi

# 复制项目文件
echo -e "${YELLOW}[2/8] 复制项目文件...${NC}"
cp -r ./* "$PROJECT_DIR/"
cd "$PROJECT_DIR"

# 安装系统依赖
echo -e "${YELLOW}[3/8] 安装系统依赖...${NC}"
if [ "$OS" = "ubuntu" ] || [ "$OS" = "debian" ]; then
    apt update -y
    apt install -y python3 python3-pip python3-venv curl git \
        libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libxkbcommon0 \
        libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2
elif [ "$OS" = "centos" ] || [ "$OS" = "rhel" ] || [ "$OS" = "rocky" ]; then
    yum install -y python3 python3-pip python3-venv curl git \
        alsa-lib cups-libs gtk3 libXcomposite libXcursor libXdamage libXi libXtst nss atk at-spi2-atk
else
    echo -e "${RED}不支持的操作系统: $OS${NC}"
    exit 1
fi

# 创建虚拟环境
echo -e "${YELLOW}[4/8] 创建 Python 虚拟环境...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# 安装 Python 依赖
echo -e "${YELLOW}[5/8] 安装 Python 依赖...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

# 安装 Playwright 浏览器
echo -e "${YELLOW}[6/8] 安装 Playwright 浏览器...${NC}"
python -m playwright install chromium

# 初始化配置文件
echo -e "${YELLOW}[7/8] 初始化配置文件...${NC}"
if [ ! -f config.py ]; then
    cp config.example.py config.py
    echo -e "${GREEN}✅ 配置文件已创建${NC}"
fi

# 创建 systemd 服务
echo -e "${YELLOW}[8/8] 创建系统服务...${NC}"
cat > /etc/systemd/system/$SERVICE_NAME.service << SERVICE
[Unit]
Description=Taobao Category Query Tool
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$PROJECT_DIR
Environment="PATH=$PROJECT_DIR/venv/bin"
ExecStart=$PROJECT_DIR/venv/bin/python $PROJECT_DIR/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
SERVICE

# 启动服务
systemctl daemon-reload
systemctl enable $SERVICE_NAME
systemctl start $SERVICE_NAME

# 获取服务器 IP
SERVER_IP=$(curl -s ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}')

echo ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}✅ 部署成功！${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo -e "${BLUE}📝 后续操作：${NC}"
echo "1. 编辑配置文件："
echo "   nano $PROJECT_DIR/config.py"
echo "   修改 ADMIN_PASSWORD 为你自己的密码"
echo ""
echo "2. 访问应用："
echo "   首页: http://$SERVER_IP:5000"
echo "   管理页: http://$SERVER_IP:5000/admin"
echo ""
echo -e "${BLUE}🔧 常用命令：${NC}"
echo "   查看状态:  sudo systemctl status $SERVICE_NAME"
echo "   查看日志:  sudo journalctl -u $SERVICE_NAME -f"
echo "   重启服务:  sudo systemctl restart $SERVICE_NAME"
echo "   停止服务:  sudo systemctl stop $SERVICE_NAME"
echo ""
echo -e "${YELLOW}⚠️  注意：首次使用请先访问 /admin 配置 Cookie 和 API Key${NC}"
