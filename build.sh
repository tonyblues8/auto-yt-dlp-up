#!/bin/bash
set -e
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

[[ -d "./output/bin/ytup" ]] && rm -rf "./output/bin/ytup"
mkdir -p ./output/bin/ytup

cp -rf ./yt-dlp/ss ./output/bin/ytup

echo "开始构建yt-dlp..."
c++ -std=c++17 -arch x86_64 -arch arm64 -o ./output/bin/ytup/build ./yt-dlp/build.cpp ./yt-dlp/http_downloader.mm -framework Foundation -framework Cocoa -mmacosx-version-min=10.10 && echo "完成构建yt-dlp..." || { echo "编译失败"; exit 1; }
#&& ./output/bin/ytup/build 1
chmod +x ./output/bin/ytup/build


if [[ -d "/Applications/熊猫下载.app/Contents/Resources/zsprundir/bin" ]]; then
    [[ -d "/Applications/熊猫下载.app/Contents/Resources/zsprundir/bin/ytup" ]] && rm -rf "/Applications/熊猫下载.app/Contents/Resources/zsprundir/bin/ytup"
    if cp -rf "./output/bin/ytup" "/Applications/熊猫下载.app/Contents/Resources/zsprundir/bin/"; then
        echo "✅ 移动成功:ytup"
    else
        echo "❌ 移动失败: ./output/bin/ytup"
        exit 1
    fi
else
    echo "❌ 目标目录不存在:/Applications/熊猫下载.app/Contents/Resources/zsprundir/bin"
    exit 1
fi
  EXECUTABLE_PATH="/Applications/熊猫下载.app/Contents/Resources/zsprundir/bin/ytup"
  REMOTE_PATH="/home/ubuntu/zspcms/afile/opt/lampp/htdocs/tp/public/zspdl/"
  REMOTE_PATH2="/home/ubuntu/zspcms/afile/opt/lampp/htdocs/tp/public/zspdl/ytup/build"
source /usr/local/bin/zsshp
check_dependencies

if test_connection; then
    # 使用 sshpass 和 scp 进行文件传输
    sshpass -e rsync -avz --progress -e "ssh -o ConnectTimeout=10" "${EXECUTABLE_PATH}" "${REMOTE_USER}@${REMOTE_HOST}:${REMOTE_PATH}"
    # 等待 scp 传输完成
    wait
    RemoteCMD "/usr/bin/md5sum '$REMOTE_PATH2' | /usr/bin/cut -d' ' -f1 > /home/ubuntu/zspcms/afile/opt/lampp/htdocs/tp/public/zspdl/buildmd5"
    wait
    echo "文件上传、MD5计算完成"
else
    exit 1
fi

echo -e "${GREEN}========================================${NC}"
echo "完成: yt-dlp,oKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK!"
echo -e "${GREEN}========================================${NC}"