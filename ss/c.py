#!/usr/bin/env python3
import os
import shutil
import tempfile
import sys
from datetime import datetime

def backup_file(file_path):
    """创建带时间戳的备份文件"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    backup_path = f"{file_path}.bak_{timestamp}"
    try:
        shutil.copy2(file_path, backup_path)
        return backup_path
    except Exception as e:
        print(f"备份失败：{e}")
        return None

def _exit(status=0, *args):
    for msg in args:
        sys.stderr.write(msg)
    raise SystemExit(status)

def process_modifications(file_path, modifications):
    """处理单个文件的所有修改"""
    if not os.path.isfile(file_path):
        _exit(-1, f'\n文件不存在：{file_path}')

    # 创建备份
    backup_path = backup_file(file_path)
    if not backup_path:
        _exit(-1, f'\n备份文件失败：{file_path}')

    # 读取文件内容
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        _exit(-1, f'\n读取失败：{file_path} - {e}')

    # 收集所有插入操作
    insertions = []
    for mod in modifications:
        target = mod['target']
        insert_lines = [line + '\n' for line in mod['lines']]
        position = mod['position']

        # 查找所有匹配行
        for idx, line in enumerate(lines):
            if target in line:
                insert_at = idx if position == 'above' else idx + 1
                insertions.append((insert_at, insert_lines))
        if not insertions:
            _exit(-1, f'\n未找到目标内容：{file_path}')

    if not insertions:
        _exit(-1, f'\n未找到目标内容：{file_path}')

    # 逆序插入避免行号变化
    insertions.sort(reverse=True, key=lambda x: x[0])
    for idx, content in insertions:
        lines[idx:idx] = content

    # 写入修改
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"修改成功：{file_path} -> {backup_path}")
    except Exception as e:
        _exit(-1, f'\n写入失败：{file_path} - {e}')

def process_modificationsbak(file_path, modifications):
    """处理单个文件的所有修改"""
    if not os.path.isfile(file_path):
        print(f"文件不存在：{file_path}")
        return

    # 创建备份
    backup_path = backup_file(file_path)
    if not backup_path:
        print(f"跳过未备份文件：{file_path}")
        return

    # 读取文件内容
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        print(f"读取失败：{file_path} - {e}")
        return

    # 收集所有插入操作
    insertions = []
    for mod in modifications:
        target = mod['target']
        insert_lines = [line + '\n' for line in mod['lines']]
        position = mod['position']

        # 查找所有匹配行
        for idx, line in enumerate(lines):
            if target in line:
                insert_at = idx if position == 'above' else idx + 1
                insertions.append((insert_at, insert_lines))

    if not insertions:
        print(f"未找到目标内容：{file_path}")
        return

    # 逆序插入避免行号变化
    insertions.sort(reverse=True, key=lambda x: x[0])
    for idx, content in insertions:
        lines[idx:idx] = content

    # 写入修改
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"修改成功：{file_path} -> {backup_path}")
    except Exception as e:
        print(f"写入失败：{file_path} - {e}")

if __name__ == "__main__":

    if len(sys.argv) > 1:
        fildir=sys.argv[1]
    else:
        _exit(-1, f'\n请输入参数')
    # 初始文件复制
    #shutil.copy2('/Users/tony/Desktop/update/zplayer.py', './yt_dlp/utils/zplayer.py')
    #shutil.copy2('/Users/tony/Desktop/update/zyc.py', './yt_dlp/postprocessor/zyc.py')

    new_file = f"{fildir}/yt_dlp/postprocessor/ffmpeg.py"
    if os.path.exists(new_file):
        with open(new_file, 'r', encoding='utf-8') as f:
            content = f.read()
        with open(new_file, 'w', encoding='utf-8') as f:
            f.write(content)

    # 完整配置项（所有原始修改）
    full_config = [
        # YoutubeDL.py 修改项
        {
            "file": f"{fildir}/yt_dlp/YoutubeDL.py",
            "mods": [
                {
                    "target": "from .version import CHANNEL, ORIGIN, RELEASE_GIT_HEAD, VARIANT, __version__",
                    "lines": [
                        '#zplayerstart',
                        'from .utils.zplayer import (',
                        '    repsub,', '    chmod,', '    files,', '    all_files,',
                        '    remove_files,', '    remove_all_files,', '    writefileplog,',
                        '    writefileflog,', '    fixvideoencode,', '    check_timescale,',
                        '    check_corrupt_header,', '    check_av_sync,', ')',
                        '#zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "def _catch_unsafe_extension_error(func):",
                    "lines": [
                        '#zplayerstart',
                        'if os.name == \'nt\':',
                        '    with tempfile.NamedTemporaryFile(delete=False, mode=\'w\', suffix=\'.bat\') as temp_script:',
                        '        temp_script.write("echo %PATH%\\n")',
                        '        temp_script_path = temp_script.name',
                        '    result = subprocess.run([temp_script_path], stdout=subprocess.PIPE, text=True, shell=True)',
                        '    user_path = result.stdout.strip()',
                        '    shellpath = os.path.join(os.environ[\'USERPROFILE\'], "zsprundir")',
                        '    os.environ[\'PATH\'] = f"{user_path};{shellpath}\\bin;{os.environ[\'PATH\']}"',
                        '    zsplocalfilename=None',
                        '    m1=None',
                        '    os.remove(temp_script_path)',
                        'else:',
                        '    with tempfile.NamedTemporaryFile(delete=False, mode=\'w\', suffix=\'.sh\') as temp_script:',
                        '        temp_script.write("source ~/.bash_profile\\n")',
                        '        temp_script.write("echo $PATH\\n")',
                        '        temp_script_path = temp_script.name',
                        '    environresult = subprocess.run([\'bash\', temp_script_path], stdout=subprocess.PIPE, text=True)',
                        '    user_path = environresult.stdout.strip()',
                        '    shellpath = os.path.join(os.environ[\'HOME\'], "zsprundir")',
                        '    os.environ[\'PATH\'] = f"{user_path}:/bin:/usr/local/bin:/usr/bin:/usr/sbin:/opt/local/bin:{shellpath}/bin:{os.environ[\'PATH\']}"',
                        '    zsplocalfilename=None',
                        '    m1=None',
                        '    os.remove(temp_script_path)',
                        '#zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "self.params = params",
                    "lines": [
                        '        #zplayerstart',
                        '        global m1',
                        '        if params[\'paths\']:',
                        '            if params[\'paths\'][\'home\']:',
                        '                m1=params[\'paths\'][\'home\']',
                        '        else:',
                        '            m1=os.path.expanduser(\'~\')',
                        '        params2 = {\'download_archive\':\'%s/archive.txt\' % m1,\'ffmpeg_location\':\'%s/zsprundir/bin\' % os.path.expanduser(\'~\'),}',
                        '        params.update(params2)',
                        '        self.starttimetag = 0',
                        '        self.endtimetag = 0',
                        '        self.waittimetag = 60',
                        '        #zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "filename = join_nonempty(no_ext[:trim_file_name], *ext, delim=\'.\')",
                    "lines": [
                        '            #zplayerstart',
                        '            filename = repsub(filename)',
                        '            global zsplocalfilename',
                        '            zsplocalfilename=m1+\'/\'+filename',
                        '            #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "self._num_downloads += 1",
                    "lines": [
                        '        #zplayerstart',
                        '        self.endtimetag = time.time()',
                        '        pandntag = self.endtimetag - self.starttimetag',
                        '        if pandntag > self.waittimetag:',
                        '            self.starttimetag = time.time()',
                        '            YELLOW = "\\033[93m"',
                        '            RESET = "\\033[0m"',
                        '            self.to_screen(f\'{YELLOW}{self.waittimetag}reget cookie...{pandntag}s{RESET}\')',
                        '            load_cookies(self.params.get(\'cookiefile\'), self.params.get(\'cookiesfrombrowser\'), self)',
                        '        #zplayerend'
                    ],
                    "position": "below"
                }
            ]
        },

        # __init__.py 修改项
        {
            "file": f"{fildir}/yt_dlp/__init__.py",
            "mods": [
                {
                    "target": "from .YoutubeDL import YoutubeDL",
                    "lines": [
                        '#zplayerstart',
                        'import subprocess', 'import time', 'import hashlib',
                        'from .utils.zplayer import (', '    chmod,', ')',
                        'zspdownloadprocesse = None', 'zspdownloadfilenamee = None',
                        'thisturlcj = None', '#zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "sys.stderr.write(msg)",
                    "lines": [
                        '    #zplayerstart',
                        '    deltempfile()',
                        '    #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "def main(argv=None):",
                    "lines": [
                        '#zplayerstart',
                        'def deltempfile():',
                        '    if os.path.exists(zspdownloadprocesse):',
                        '     time.sleep(8)',
                        '     with open(zspdownloadprocesse, \'w\', encoding=\'utf-8\') as fs:',
                        '      fs.write("[info] Alltaskshavebeenfinished\\n")',
                        '     chmod(zspdownloadprocesse, 777)',
                        '    time.sleep(5)',
                        '    if os.path.exists(zspdownloadprocesse):os.remove(zspdownloadprocesse)',
                        '#zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "except (CookieLoadError, DownloadError):",
                    "lines": [
                        '        #zplayerstart',
                        '        deltempfile()',
                        '        #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "except SameFileError as e:",
                    "lines": [
                        '        #zplayerstart',
                        '        deltempfile()',
                        '        #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "except KeyboardInterrupt:",
                    "lines": [
                        '        #zplayerstart',
                        '        deltempfile()',
                        '        #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "except BrokenPipeError as e:",
                    "lines": [
                        '        #zplayerstart',
                        '        deltempfile()',
                        '        #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "except optparse.OptParseError as e:",
                    "lines": [
                        '        #zplayerstart',
                        '        deltempfile()',
                        '        #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "with YoutubeDL(ydl_opts) as ydl:",
                    "lines": [
                        '    #zplayerstart',
                        '    global thisturlcj',
                        '    thisturlcj = str(all_urls).replace("[\\\'", "").replace("\\\']", "").strip()',
                        '    thisturlcj = hashlib.md5(thisturlcj.encode(\'utf-8\')).hexdigest()',
                        '    global zspdownloadprocesse',
                        '    global zspdownloadfilenamee',
                        '    zspdownloadprocesse = "%s/zsprundir/zsp_p_%s.txt"%(os.path.expanduser(\'~\'),thisturlcj)',
                        '    zspdownloadfilenamee = "%s/zsprundir/zsp_f_%s.txt"%(os.path.expanduser(\'~\'),thisturlcj)',
                        '    #zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "return ParsedOptions(parser, opts, urls, {",
                    "lines": [
                        '        #zplayerstart',
                        '        \'coverfile\': opts.coverfile,',
                        '        \'addvideo\': opts.addvideo,',
                        '        \'addass\': opts.addass,',
                        '        \'addpt\': opts.addpt,',
                        '        \'h265\': opts.h265,',
                        '        #zplayerend'
                    ],
                    "position": "below"
                }
            ]
        },

        # options.py 修改项
        {
            "file": f"{fildir}/yt_dlp/options.py",
            "mods": [
                {
                    "target": "parser.add_option_group(general)",
                    "lines": [
                        '    #zplayerstart',
                        '    filesystem.add_option(',
                        '        \'--ASS\',',
                        '        dest=\'addass\', metavar=\'FILE\',',
                        '        help=\'default add head video\')',
                        '    filesystem.add_option(',
                        '        \'-V\',',
                        '        dest=\'addvideo\', metavar=\'FILE\',',
                        '        help=\'default add head video\')',
                        '    filesystem.add_option(',
                        '        \'-B\',',
                        '        dest=\'coverfile\', metavar=\'FILE\',',
                        '        help=\'default cover image\')',
                        '    postproc.add_option(',
                        '        \'--addpt\',',
                        '        action=\'store_true\', dest=\'addpt\', default=False,',
                        '        help=\'Convert video files add head movie)\')',
                        '    postproc.add_option(',
                        '        \'--h265\',',
                        '        action=\'store_true\', dest=\'h265\', default=False,',
                        '        help=\'Convert video files with libx265)\')',
                        '    #zplayerend'
                    ],
                    "position": "above"
                }
            ]
        },

        # common.py 修改项
        {
            "file": f"{fildir}/yt_dlp/postprocessor/common.py",
            "mods": [
                {
                    "target": "os.utime(path, (atime, mtime))",
                    "lines": [
                        '            #zplayerstart',
                        '            access_time = time.time()',
                        '            os.utime(path, (access_time, access_time))',
                        '            #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "import os",
                    "lines": [
                        '#zplayerstart',
                        'import time',
                        '#zplayerend'
                    ],
                    "position": "below"
                }
            ]
        },

        # embedthumbnail.py 修改项
        {
            "file": f"{fildir}/yt_dlp/postprocessor/embedthumbnail.py",
            "mods": [
                {
                    "target": "from ..utils import (",
                    "lines": [
                        '#zplayerstart',
                        'from ..utils.zplayer import (',
                        '    remove_files,', ')',
                        '#zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "if not info.get(\'thumbnails\'):",
                    "lines": [
                        '        #zplayerstart',
                        '            """',
                        '        #zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "mtime = os.stat(filename).st_mtime",
                    "lines": [
                        '        #zplayerstart',
                        '            """',
                        '        #zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "temp_filename = prepend_extension(filename, \'temp\')",
                    "lines": [
                        '        #zplayerstart',
                        '        artworkpic = self.get_param(\'coverfile\')',
                        '        if artworkpic:',
                        '            self.to_screen(f\'embed coverfile:{artworkpic}\')',
                        '            if os.path.exists(artworkpic):',
                        '                artworkpicname = os.path.basename(artworkpic)',
                        '                shutil.copy2(artworkpic, f\'{os.path.expanduser("~")}/zsprundir/source/{artworkpicname}\')',
                        '            else:',
                        '                self.to_screen(f\'{artworkpic}文件不存在\')',
                        '                shutil.copy2(\'%s/zsprundir/source/zplayer.png\' % os.path.expanduser(\'~\'), \'%s/zsprundir/source/artworkpictmp.png\' % os.path.expanduser(\'~\'))',
                        '            pic = {\'thumbnails\':[{\'filepath\':f\'{os.path.expanduser("~")}/zsprundir/source/{artworkpicname}\',\'url\':\'\'}]}',
                        '            if info.get(\'thumbnails\'):del info[\'thumbnails\']',
                        '            info.update(pic)',
                        '            webpicdir = os.path.dirname(filename)',
                        '            file_name_without_ext = os.path.splitext(filename)[0]',
                        '            remove_files(webpicdir, f\'{file_name_without_ext}.webp\', show = False)',
                        '            remove_files(webpicdir, f\'{file_name_without_ext}.jpg\', show = False)',
                        '            remove_files(webpicdir, f\'{file_name_without_ext}.jpeg\', show = False)',
                        '            remove_files(webpicdir, f\'{file_name_without_ext}.png\', show = False)',
                        '            remove_files(webpicdir, f\'{file_name_without_ext}.gif\', show = False)',
                        '            remove_files(webpicdir, f\'{file_name_without_ext}.bmp\', show = False)',
                        '        elif not info.get(\'thumbnails\'):',
                        '            self.to_screen(\'没有可嵌入的缩略图，使用默认图片\')',
                        '            shutil.copy2(\'%s/zsprundir/source/zplayer.png\' % os.path.expanduser(\'~\'), \'%s/zsprundir/source/artworkpictmp.png\' % os.path.expanduser(\'~\'))',
                        '            pic = {\'thumbnails\':[{\'filepath\':\'%s/zsprundir/source/artworkpictmp.png\' % os.path.expanduser(\'~\'),\'url\':\'\'}]}',
                        '            info.update(pic)',
                        '        idx = next((-i for i, t in enumerate(info[\'thumbnails\'][::-1], 1) if t.get(\'filepath\')), None)',
                        '        if idx is None:',
                        '            self.to_screen(\'没有可用的本地缩略图\')',
                        '            return [], info',
                        '        thumbnail_filename = info[\'thumbnails\'][idx][\'filepath\']',
                        '        if not os.path.exists(thumbnail_filename):',
                        '            self.report_warning(\'缩略图文件不存在\')',
                        '            return [], info',
                        '        convertor = FFmpegThumbnailsConvertorPP(self._downloader)',
                        '        convertor.fixup_webp(info, idx)',
                        '        original_thumbnail = thumbnail_filename = info[\'thumbnails\'][idx][\'filepath\']',
                        '        thumbnail_ext = os.path.splitext(thumbnail_filename)[1][1:]',
                        '        if info[\'ext\'] not in (\'mkv\', \'mka\') and thumbnail_ext not in (\'jpg\'):',
                        '            thumbnail_filename = convertor.convert_thumbnail(thumbnail_filename, \'jpg\')',
                        '            thumbnail_ext = \'jpg\'',
                        '        #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "converted = original_thumbnail != thumbnail_filename",
                    "lines": [
                        '        #zplayerstart',
                        '        if converted or not self._already_have_thumbnail:',
                        '            newpicfilename = f"{filename}.{thumbnail_ext}"',
                        '            shutil.copy2(f"{thumbnail_filename}", f"{newpicfilename}")',
                        '            image = Image.open(f"{newpicfilename}")',
                        '            new_size = (640, 360)',
                        '            resized_image = image.resize(new_size, Image.Resampling.LANCZOS)',
                        '            resized_image.save(f"{newpicfilename}", quality=50)',
                        '            outputcover_dir = os.path.dirname(filename)',
                        '            coverimgfile = os.path.join(f\'{outputcover_dir}\', f\'cover.{thumbnail_ext}\')',
                        '            if not os.path.exists(coverimgfile):',
                        '                shutil.copy2(f"{newpicfilename}", f"{coverimgfile}")',
                        '            temphtml = os.path.join(outputcover_dir, "index.html")',
                        '            if not os.path.exists(temphtml):',
                        '                html_content = "<!DOCTYPE html>\\n<html>\\n<head>\\n    <title>Zplayer</title>\\n</head>\\n<body>\\n<a href=\'https://mv.6deng.cn:8443/mobile/app\'><img style=\'max-height:100vh;max-width:100vw;\' src=\'cover."+f"{thumbnail_ext}"+"\'><br>点击下载Zplayer</a></body>\\n</html>"',
                        '                with open(temphtml, \'w\') as file:',
                        '                    file.write(html_content)',
                        '        else:',
                        '            newpicfilename = f"{filename}.{thumbnail_ext}"',
                        '            shutil.copy2(f"{thumbnail_filename}", f"{newpicfilename}")',
                        '            image = Image.open(f"{newpicfilename}")',
                        '            new_size = (640, 360)',
                        '            resized_image = image.resize(new_size, Image.Resampling.LANCZOS)',
                        '            resized_image.save(f"{newpicfilename}", quality=50)',
                        '            outputcover_dir = os.path.dirname(filename)',
                        '            coverimgfile = os.path.join(f"{outputcover_dir}", f"cover.{thumbnail_ext}")',
                        '            if not os.path.exists(coverimgfile):',
                        '                shutil.copy2(f"{newpicfilename}", f"{coverimgfile}")',
                        '            temphtml = os.path.join(outputcover_dir, "index.html")',
                        '            if not os.path.exists(temphtml):',
                        '                html_content = "<!DOCTYPE html>\\n<html>\\n<head>\\n    <title>Zplayer</title>\\n</head>\\n<body>\\n<a href=\'https://mv.6deng.cn:8443/mobile/app\'><img style=\'max-height:100vh;max-width:100vw;\' src=\'cover."+f"{thumbnail_ext}"+"\'><br>点击下载Zplayer</a></body>\\n</html>"',
                        '                with open(temphtml, \'w\') as file:',
                        '                    file.write(html_content)',
                        '        #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "import subprocess",
                    "lines": [
                        '#zplayerstart',
                        'import shutil',
                        'from PIL import Image',
                        '#zplayerend'
                    ],
                    "position": "below"
                }
            ]
        },

        # _utils.py 修改项
        {
            "file": f"{fildir}/yt_dlp/utils/_utils.py",
            "mods": [
                {
                    "target": "DEFAULT_OUTTMPL = {",
                    "lines": [
                        '#zplayerstart',
                        '"""',
                        '#zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "OUTTMPL_TYPES = {",
                    "lines": [
                        '#zplayerstart',
                        '"""',
                        'DEFAULT_OUTTMPL = {',
                        '    \'default\': \'%(playlist|unknown)s/%(playlist_index|0001)04d-%(title)s.%(ext)s\',',
                        '    \'chapter\': \'%(title)s - %(section_number)03d %(section_title)s [%(id)s].%(ext)s\',',
                        '}',
                        '#zplayerend'
                    ],
                    "position": "above"
                }
            ]
        },

        # ffmpeg.py 修改项
        {
            "file": f"{fildir}/yt_dlp/postprocessor/ffmpeg.py",
            "mods": [
                {
                    "target": "self.write_debug(f\'ffmpeg command line: {shell_quote(cmd)}\')",
                    "lines": [
                        '        #zplayerstart',
                        '        """',
                        '        #zplayerend'
                    ],
                    "position": "below"
                },
                {
                    "target": "def run_ffmpeg(self, path, out_path, opts,",
                    "lines": [
                        '        #zplayerstart',
                        '        """',
                        '        self.to_screen(f"ffmpeg command line: {shell_quote(cmd)}")',
                        '        try:',
                        '            returncode, stderr = process_output(cmd, shell=False)',
                        '            if returncode not in variadic(expected_retcodes):',
                        '                self.write_debug(stderr)',
                        '                raise FFmpegPostProcessorError(stderr.strip().splitlines()[-1])',
                        '            for out_path, _ in output_path_opts:',
                        '                if out_path:',
                        '                    self.try_utime(out_path, oldest_mtime, oldest_mtime)',
                        '            return stderr',
                        '        except Exception as e:',
                        '            self.write_debug(str(e))',
                        '            raise FFmpegPostProcessorError(str(e))',
                        '        #zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "from ..utils import (",
                    "lines": [
                        '#zplayerstart',
                        'from ..utils.zplayer import (',
                        '    process_output,', ')',
                        '#zplayerend'
                    ],
                    "position": "above"
                },
                {
                    "target": "return sub_filenames, info",
                    "lines": [
                        '            #zplayerstart',
                        '            if new_ext == \'ass\':',
                        '                with open(new_file, \'r\', encoding=\'utf-8\') as f:',
                        '                    content = f.read()',
                        '                pattern = r"Style: Default,Arial,16,&Hffffff,&Hffffff,&H0,&H0,0,0,0,0,100,100,0,0,1,1,0,2,10,10,10,1"',
                        '                pattern2 = r"\\\\N"',
                        '                replacement = r"Style: Default,华康新综艺W7(P),14,&Hffffff,&Hffffff,&H0,&H0,0,0,0,0,100,100,0,0,1,0.5,0,2,10,10,10,1"',
                        '                replacement2 = r"\\\\N\\\\N"',
                        '                content = re.sub(pattern, replacement, content)',
                        '                content = re.sub(pattern2, replacement2, content)',
                        '                with open(new_file, \'w\', encoding=\'utf-8\') as f:',
                        '                    f.write(content)',
                        '            else:',
                        '                with open(new_file, \'r\', encoding=\'utf-8\') as f:',
                        '                    content = f.read()',
                        '                pattern = r"Arial"',
                        '                replacement = r"华康新综艺W7(P)"',
                        '                content = re.sub(pattern, replacement, content)',
                        '                with open(new_file, \'w\', encoding=\'utf-8\') as f:',
                        '                    f.write(content)',
                        '            #zplayerend'
                    ],
                    "position": "above"
                }
            ]
        },

        # __init__.py (postprocessor) 修改项
        {
            "file": f"{fildir}/yt_dlp/postprocessor/__init__.py",
            "mods": [
                {
                    "target": "from .ffmpeg import (",
                    "lines": [
                        '#zplayerstart',
                        'from .zyc import (',
                        '    Zych265PP,',
                        '    ZycaddptPP,',
                        '    ZyaddvPP,',
                        '    ZyaddassPP,', ')',
                        '#zplayerend'
                    ],
                    "position": "above"
                }
            ]
        },

        # pyproject.toml 修改项
        {
            "file": f"{fildir}/pyproject.toml",
            "mods": [
                {
                    "target": "brotli; implementation_name=='cpython'",
                    "lines": [
                        '    "localStoragePy",',
                        '    "Foundation",',
                        '    "ttkbootstrap",',
                        '    "PyExecJS",',
                        '    "Pillow",',
                    ],
                    "position": "above"
                }
            ]
        }
    ]

    # 执行所有文件修改
    for config in full_config:
        process_modifications(config["file"], config["mods"])