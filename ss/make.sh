#!/bin/bash
#set -x
export LC_ALL=C;export LANG=zh_CN.UTF-8
normalize_path() {
    local path="$1"
    local normalized result

    # 检查空路径
    if [[ -z "$path" ]]; then
        echo ""
        return 1
    fi

    # 根据操作系统选择最佳方法
    case "$OSTYPE" in
        linux*)
            # Linux
            if command -v realpath >/dev/null 2>&1; then
                normalized=$(realpath -m "$path" 2>/dev/null)
            else
                normalized=$(readlink -f "$path" 2>/dev/null)
            fi
            ;;
        darwin*)
            # macOS
            if command -v grealpath >/dev/null 2>&1; then
                normalized=$(grealpath -m "$path" 2>/dev/null)
            elif command -v realpath >/dev/null 2>&1; then
                normalized=$(realpath -m "$path" 2>/dev/null)
            else
                # macOS fallback
                local dir_name="$(dirname "$path")"
                local file_name="$(basename "$path")"
                if [[ -d "$dir_name" ]]; then
                    normalized="$(cd "$dir_name" && pwd)/$file_name"
                else
                    normalized="$path"
                fi
            fi
            ;;
        msys*|cygwin*)
            # Windows (Git Bash/Cygwin)
            if command -v cygpath >/dev/null 2>&1; then
                normalized=$(cygpath -w "$path" 2>/dev/null)
            else
                local dir_name="$(dirname "$path")"
                local file_name="$(basename "$path")"
                if [[ -d "$dir_name" ]]; then
                    normalized="$(cd "$dir_name" && pwd -W)/$file_name"
                    # 在 Windows 上统一使用反斜杠
                    normalized="${normalized//\//\\}"
                else
                    normalized="$path"
                fi
            fi
            ;;
        win32*)
            # 原生 Windows (如果通过其他方式运行)
            normalized="$path"
            # 确保使用反斜杠
            normalized="${normalized//\//\\}"
            ;;
        *)
            # 其他系统使用通用方法
            local dir_name="$(dirname "$path")"
            local file_name="$(basename "$path")"
            if [[ -d "$dir_name" ]]; then
                normalized="$(cd "$dir_name" && pwd)/$file_name"
            else
                normalized="$path"
            fi
            ;;
    esac

    # 如果上述方法失败，使用通用 fallback
    if [[ -z "$normalized" ]]; then
        local dir_name="$(dirname "$path")"
        local file_name="$(basename "$path")"
        if [[ -d "$dir_name" ]]; then
            normalized="$(cd "$dir_name" && pwd)/$file_name"
        else
            normalized="$path"
        fi
    fi

    echo "$normalized"
}

#shellpath=$(pwd)
shellpath="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
echo $shellpath
zplayfile=$(normalize_path "$shellpath/zplayer.py")

tzplayfile=$(normalize_path "$shellpath/../yt-dlp/yt_dlp/utils/zplayer.py")
zycfile=$(normalize_path "$shellpath/zyc.py")
tzycfile=$(normalize_path "$shellpath/../yt-dlp/yt_dlp/postprocessor/zyc.py")

ytdlpfile=$(normalize_path "$shellpath/../yt-dlp/yt-dlp")
tytdlpfilepath=$(normalize_path "/Applications/熊猫下载.app/Contents/Resources/zsprundir/bin/")
tytdlpfilepath2=$(normalize_path "$HOME/zsprundir/bin/")
ytdlpfile1=$(normalize_path "$shellpath/../yt-dlp/yt-dlp.1")
cfilepath=$(normalize_path "$shellpath/../yt-dlp/c.py")
makehome=$(normalize_path "$shellpath/../yt-dlp")

echo "ytdlpfile: $ytdlpfile"
echo "tytdlpfilepath: $tytdlpfilepath"
echo "tytdlpfilepath2: '$tytdlpfilepath2'"

cp -f "$zplayfile" "$tzplayfile"
cp -f "$zycfile" "$tzycfile"

filefath=$(normalize_path "$shellpath/../yt-dlp")

echo "filefath::::::::::::::::::::::: '$filefath'"

if [[ $1 == 1 ]]; then
$cfilepath $filefath && echo "修改文件成功" || { echo "修改文件失败"; exit 1; }
fi

[[ -f "$ytdlpfile" ]] && rm -f "$ytdlpfile"
[[ -f "$ytdlpfile1" ]] && rm -f "$ytdlpfile1"
#make clean all
# > /dev/null 2>&1
#make lazy-extractors yt-dlp
make -C "$makehome"
# > /dev/null 2>&1 &

#sleep 10
#> /dev/null 2>&1
#make && [[ -f ./yt-dlp ]] || { echo "编译失败"; exit 1; }

[[ -f "$ytdlpfile" ]] && cp -rf "$ytdlpfile" "$tytdlpfilepath" && echo "拷贝文件到程序目录成功"
[[ -f "$ytdlpfile" ]] && cp -rf "$ytdlpfile" "$tytdlpfilepath2"  && echo "拷贝文件到HOME目录成功"

exit 1
