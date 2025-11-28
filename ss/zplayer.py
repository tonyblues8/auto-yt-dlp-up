import stat
import glob
import re
import os
import io
import subprocess
import json
import tempfile
import importlib
import subprocess
import threading
import sys,time
from queue import Queue, Empty

import itertools

from ._utils import (
    prepend_extension,
    write_string,
)
if os.name == 'nt':
    with tempfile.NamedTemporaryFile(delete=False, mode='w', suffix='.bat') as temp_script:
        temp_script.write("echo %PATH%\n")
        temp_script_path = temp_script.name
    result = subprocess.run([temp_script_path], stdout=subprocess.PIPE, text=True, shell=True)
    user_path = result.stdout.strip()
    shellpath = os.path.join(os.environ['USERPROFILE'], "zsprundir")
    os.environ['PATH'] = f"{user_path};{shellpath}\\bin;{os.environ['PATH']}"
    os.remove(temp_script_path)
else:
    with tempfile.NamedTemporaryFile(delete=False, mode='w', suffix='.sh') as temp_script:
        temp_script.write("source ~/.bash_profile\n")
        temp_script.write("echo $PATH\n")
        temp_script_path = temp_script.name
    environresult = subprocess.run(['bash', temp_script_path], stdout=subprocess.PIPE, text=True)
    user_path = environresult.stdout.strip()
    shellpath = os.path.join(os.environ['HOME'], "zsprundir")
    os.environ['PATH'] = f"{user_path}:/bin:/usr/local/bin:/usr/bin:/usr/sbin:/opt/local/bin:{shellpath}/bin:{os.environ['PATH']}"
    os.remove(temp_script_path)

MODULE_TO_PACKAGE = {
    # 图像处理
    "PIL": "Pillow",                # Pillow

    # OpenCV
    "cv2": "opencv-python",

    # 网页爬虫/解析
    "bs4": "beautifulsoup4",        # BeautifulSoup
    "sklearn": "scikit-learn",      # scikit-learn
    "yaml": "PyYAML",               # PyYAML
    "dateutil": "python-dateutil",  # dateutil

    # GUI / macOS
    "wx": "wxPython",
    "Foundation": "pyobjc-framework-Cocoa",  # 官方 macOS Cocoa
    "AppKit": "pyobjc-framework-Cocoa",
    "foundation": "Foundation",             # conda-forge 或 PyPI 的 Foundation 封装

    # JS 执行
    "execjs": "PyExecJS",

    # 加密
    "Crypto": "pycryptodome",       # pycryptodome
    "Crypto.Cipher": "pycryptodome",
    "Crypto.Random": "pycryptodome",
    "OpenSSL": "pyOpenSSL",         # pyOpenSSL
}

def get_package_name(module_name: str) -> str:
    """根据模块名返回 pip 包名，如果没有特殊映射，就返回自己"""
    return MODULE_TO_PACKAGE.get(module_name, module_name)



def is_module_installed(module_name):
    """"""
    try:
        importlib.import_module(module_name)
        return True
    except ImportError:
        return False

def check_modules_installed(modules):
    """"""
    not_installed = [module for module in modules if not is_module_installed(module)]
    if not_installed:
        print(f"The following modules are not installed: {', '.join(not_installed)}")
        return False
    return True

def installM(package_name):
    """"""
    #if package_name == "execjs":
    #    package_name = "PyExecJS"
    #if package_name == "foundation":
    #    package_name = "Foundation"
    package_name = get_package_name(package_name)
    print(f"{package_name} module not found. Installing...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        print(f"{package_name} module has been installed.")
    except subprocess.CalledProcessError as e:
        print(f"Failed to install {package_name}. Error: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")

# 
modules_to_check = [
    "requests",
    "foundation",
    "ttkbootstrap",
    "localStoragePy",
    "mutagen",
    "execjs",
    "fake_useragent",
]

## 
#not_installed_modules = [module for module in modules_to_check if not is_module_installed(module)]
#if not_installed_modules:
#    for module_name in not_installed_modules:
#        installM(module_name)

def chmod(path, mode):
    RD, WD, XD = 4, 2, 1
    BNS = [RD, WD, XD]
    MDS = [
        [stat.S_IRUSR, stat.S_IRGRP, stat.S_IROTH],
        [stat.S_IWUSR, stat.S_IWGRP, stat.S_IWOTH],
        [stat.S_IXUSR, stat.S_IXGRP, stat.S_IXOTH]
    ]
    if isinstance(mode, int):
        mode = str(mode)
    if not re.match("^[0-7]{1,3}$", mode):
        raise Exception("mode does not conform to ^[0-7]{1,3}$ pattern")
    mode = "{0:0>3}".format(mode)
    mode_num = 0
    for midx, m in enumerate(mode):
        for bnidx, bn in enumerate(BNS):
            if (int(m) & bn) > 0:
                mode_num += MDS[bnidx][midx]
    os.chmod(path, mode_num)

def writefileplog(message):
    from yt_dlp import _real_main, zspdownloadprocesse, zspdownloadfilenamee
    with io.open(zspdownloadprocesse, 'w', encoding='utf-8') as fs:
        fs.write(f'{message}')
    chmod(zspdownloadprocesse, 777)
def writefileflog(message):
    from yt_dlp import _real_main, zspdownloadprocesse, zspdownloadfilenamee
    with io.open(zspdownloadfilenamee, 'w', encoding='utf-8') as fs:
        fs.write(f'{message}')
    chmod(zspdownloadfilenamee, 777)

def repsub(text):
    # 
    clean_text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9._\-/:]', '', text)
    return clean_text

def repsub2(text):
    # 
    clean_text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\n\s\r\t,.!:?_\-/，。：！；《》？“”、]', '', text)
    return clean_text

def find_this_output_filename(output_dir, strtag):
    pattern = rf'{re.escape(strtag)}temp(\d*)\.mp4$'
    max_temp_num = 0
    for f in os.listdir(output_dir):
        match = re.match(pattern, f)
        if match:
            temp_num_str = match.group(1)
            temp_num = int(temp_num_str) if temp_num_str.isdigit() else 0
            if temp_num > max_temp_num:
                max_temp_num = temp_num
    this_temp_num = max_temp_num
    if this_temp_num == 0:
        this_temp_num = ''
    this_output_file = os.path.join(output_dir, f"{strtag}temp{this_temp_num}.mp4")
    return this_output_file

def find_next_output_filename(output_dir, strtag):
    pattern = rf'{re.escape(strtag)}temp(\d*)\.mp4$'
    max_temp_num = 0
    for f in os.listdir(output_dir):
        match = re.match(pattern, f)
        if match:
            temp_num_str = match.group(1)
            temp_num = int(temp_num_str) if temp_num_str.isdigit() else 0
            if temp_num > max_temp_num:
                max_temp_num = temp_num
    next_temp_num = max_temp_num + 1
    next_output_file = os.path.join(output_dir, f"{strtag}temp{next_temp_num}.mp4")
    return next_output_file

def create_input_files(output_dir, strtag):
    pattern = rf'{strtag}temp(\d*)\.mp4$'
    input_files = [os.path.join(output_dir, f) for f in os.listdir(output_dir) if re.match(pattern, f)]
    return input_files

def del_output_tempfiles(output_dir, strtag):
    pattern = rf'{re.escape(strtag)}temp(\d+)\.mp4$'
    max_temp_num = 0
    for f in os.listdir(output_dir):
        match = re.match(pattern, f)
        if match:
            file_path = os.path.join(output_dir, f)
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f'Removed file: {file_path}')
def getvideowh(video):
    ffprobe_path = os.path.join(os.path.expanduser('~'), 'zsprundir/bin/ffprobe')
    # 
    #height_cmd = [ffprobe_path, '-i', video, '-v', 'quiet', '-select_streams', 'v', '-show_entries', 'stream=height', '-of', 'csv=p=0']
    #result_height = subprocess.run(height_cmd, capture_output=True, text=True)
    result_height = subprocess.getoutput(os.path.expanduser('~')+'/zsprundir/bin/ffprobe -i "' + video +'" -v quiet -select_streams v -show_entries stream=height -of csv=p=0| head -n 1')
    myheight = result_height.strip()
    # 
    #width_cmd = [ffprobe_path, '-i', video, '-v', 'quiet', '-select_streams', 'v', '-show_entries', 'stream=width', '-of', 'csv=p=0']
    #result_width = subprocess.run(width_cmd, capture_output=True, text=True)
    result_width = subprocess.getoutput(os.path.expanduser('~')+'/zsprundir/bin/ffprobe -i "' + video +'" -v quiet -select_streams v -show_entries stream=width -of csv=p=0| head -n 1')
    mywidth = result_width.strip()
    if myheight and mywidth:
        return (int(mywidth), int(myheight))
    return None
def get_video_duration(video_file):
    #  ffprobe 
    cmd = [os.path.expanduser('~')+'/zsprundir/bin/ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', video_file]
    try:
        #  ffprobe 
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)

        #  JSON 
        data = json.loads(result.stdout)
        # 
        #duration = float(data['format']['duration']) * 1000000
        duration = float(data['format']['duration'])
        return duration
    except Exception as e:
        print(f"Error executing ffprobe: {e}")
        os.remove(video_file)
        return None
def calculate_total_duration(output_dir, strtag):
    pattern = rf'{re.escape(strtag)}temp(\d*)\.mp4$'
    total_duration = 0.0
    try:
        for f in os.listdir(output_dir):
            match = re.match(pattern, f)
            if match:
                file_path = os.path.join(output_dir, f)
                duration = get_video_duration(file_path)
                if duration is not None:
                    total_duration += duration
    except Exception as e:
        total_duration = 0
    return total_duration

def concat_tempfilesbak(input_files, output_file):
    try:
        #  concat  | 
        concat_str = '|'.join(input_files)
        #concat_str = '|'.join([f"{file}" for file in input_files])

        #  ffmpeg 
        cmd = [
            os.path.expanduser('~')+'/zsprundir/bin/ffmpeg', '-i', f"concat:{concat_str}", '-c', 'copy', '-y', output_file
        ]

        #  shlex 
        cmd = shlex.split(' '.join(cmd))
        #
        #print(f'concat command line: {cmd}')
        ##subprocess.run(cmd, check=True)
        _, stderr, returncode = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE, check=True)
        #_, stderr, returncode = subprocess.run(os.path.expanduser('~')+f'/zsprundir/bin/ffmpeg -i "concat:{concat_str}" -c copy -y {output_file}', stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE, check=True)
        print(f"Files have been concatenated into {output_file}")
        return returncode
    except Exception as e:
        print(f"Unexpected error during concatenation: {e}")

def run_ffmpeg_command(command, env):
    result = subprocess.run(command, capture_output=True, text=True, env=env)
    print("Command: ", " ".join(command))
    print("Return code: ", result.returncode)
    print("STDOUT: ", result.stdout)
    print("STDERR: ", result.stderr)
    if result.returncode != 0:
        raise Exception(f"Command failed with return code {result.returncode}")
    return result
def concat_tempfilesbak(input_files, output_file, duration=None):
    concat_file_content = '\n'.join([f"file '{file}'" for file in input_files])
    concat_file_path = output_file + '.txt'
    tempext = os.path.splitext(output_file)[1]
    tempoutput_file = f"{output_file}{tempext}"

    with open(concat_file_path, 'w') as concat_file:
        concat_file.write(concat_file_content)

    env = os.environ.copy()
    user_path = subprocess.run(['bash', '-c', 'echo $PATH'], capture_output=True, text=True).stdout.strip()
    shellpath = os.path.join(os.environ['HOME'], "zsprundir")
    env['PATH'] = f"{user_path}:/bin:/usr/local/bin:/usr/bin:/usr/sbin:/opt/local/bin:{shellpath}/bin:{env['PATH']}"

    cmd1 = [
        os.path.expanduser('~') + '/zsprundir/bin/ffmpeg',
        '-y',
        '-f', 'concat',
        '-v', 'quiet',
        '-safe', '0',
        '-fflags', '+genpts',
        '-i', concat_file_path,
        '-c', 'copy',
        '-async', '1',
        '-time_base', '1/1000',
        tempoutput_file
    ]
    if duration:
        cmd1.insert(-1, '-t')
        cmd1.insert(-1, str(duration))

    cmd2 = [
        os.path.expanduser('~') + '/zsprundir/bin/ffmpeg',
        '-y',
        '-v', 'quiet',
        #'-fflags', '+genpts',
        '-i', tempoutput_file,
        '-c', 'copy',
        #'-async', '1',
        #'-time_base', '1/1000',
        output_file
    ]

    try:
        run_ffmpeg_command(cmd1, env)
        run_ffmpeg_command(cmd2, env)
        os.remove(tempoutput_file)
        print(f"Files have been concatenated into {output_file}")
    except Exception as e:
        print(f"Error during concatenation: {e}")
    finally:
        os.remove(concat_file_path)

def concat_tempfiles(input_files, output_file, duration=None):
    concat_file_content = '\n'.join([f"file '{file}'" for file in input_files])
    concat_file_path = output_file + '.txt'

    with open(concat_file_path, 'w') as concat_file:
        concat_file.write(concat_file_content)

    cmd = [
        os.path.expanduser('~')+'/zsprundir/bin/ffmpeg',
        '-y',
        '-f', 'concat',
        '-v', 'quiet',
        '-safe', '0',
        '-fflags', '+genpts',
        '-i', concat_file_path,
        '-c', 'copy',
        '-async', '1',
        '-time_base', '1/1000',
        output_file
    ]
    if duration:
        cmd.insert(-1, '-t')
        cmd.insert(-1, str(duration))

    try:
        subprocess.run(cmd, check=True)
        print(f"Files have been concatenated into {output_file}")
    except Exception as e:
        print(f"Error during concatenation: {e}")
    finally:
        os.remove(concat_file_path)

def fixvideoencode(filename):
        tempoutput_file = prepend_extension(filename, 'tmp')
        cmd = [
            os.path.expanduser('~')+'/zsprundir/bin/ffmpeg',
            '-y',
            '-v', 'quiet',
            '-fflags', '+genpts',
            '-i', filename,
            '-c', 'copy',
            '-async', '1',
            '-time_base', '1/1000',
            tempoutput_file
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("Command: ", " ".join(cmd))
        print("Return code: ", result.returncode)
        print("STDOUT: ", result.stdout)
        print("STDERR: ", result.stderr)
        #os.remove(filename)
        if result.returncode == 0:
            os.replace(tempoutput_file, filename)
        return result.returncode

def get_ffprobe_output(file_path):
    try:
        result = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_format', '-show_streams', file_path],
            capture_output=True, text=True, check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error checking media file: {e.stderr}")
        return None

def check_timescale(file_path):
    try:
        cmd = [
            os.path.expanduser('~')+'/zsprundir/bin/ffprobe',
            file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return "timescale not set" in result.stderr
    except subprocess.CalledProcessError as e:
        print(f"Error checking for dropped frames: {e.stderr}")
        return False

def check_corrupt_header(file_path):
    try:
        cmd = [
            os.path.expanduser('~')+'/zsprundir/bin/ffprobe',
            '-v', 'error',
            file_path
        ]
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return False
    except subprocess.CalledProcessError:
        return True

def check_av_sync(file_path):
    try:
        cmd = [
            os.path.expanduser('~')+'/zsprundir/bin/ffprobe',
            '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=start_time', '-of', 'default=noprint_wrappers=1:nokey=1',
            file_path
        ]
        cmd2 = [
            os.path.expanduser('~')+'/zsprundir/bin/ffprobe',
            '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=start_time', '-of', 'default=noprint_wrappers=1:nokey=1',
            file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        video_start_time = float(result.stdout.strip())

        result = subprocess.run(cmd2, capture_output=True, text=True, check=True)
        audio_start_time = float(result.stdout.strip())

        return abs(video_start_time - audio_start_time) > 0.1
    except subprocess.CalledProcessError as e:
        print(f"Error checking AV sync: {e.stderr}")
        return False

def check_dropped_frames(file_path):
    try:
        cmd = [
            os.path.expanduser('~')+'/zsprundir/bin/ffmpeg',
            '-v', 'error',
            '-i', file_path,
            '-vf', 'showinfo',
            '-f', 'null',
            '-'
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return "pts" in result.stderr
    except subprocess.CalledProcessError as e:
        print(f"Error checking for dropped frames: {e.stderr}")
        return False
def check_for_aac_audio(file_path):
    try:
        cmd = [
            os.path.expanduser('~')+'/zsprundir/bin/ffmpeg',
            '-v', 'error',
            '-i', file_path,
            '-vf', 'showinfo',
            '-f', 'null',
            '-'
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return "aac" in result.stderr
    except subprocess.CalledProcessError as e:
        print(f"Error checking for AAC audio: {e.stderr}")
        return False


def repackage_video(input_path, output_path):
    try:
        subprocess.run([os.path.expanduser('~')+'/zsprundir/bin/ffmpeg', '-i', input_path, '-c', 'copy', '-v', 'quiet', output_path], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
        print(f"Video repackaged successfully: {output_path}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error repackaging video: {e}")
        return False

def reencode_audio(input_path, output_path):
    try:
        subprocess.run([os.path.expanduser('~')+'/zsprundir/bin/ffmpeg', '-i', input_path, '-v', 'quiet', '-c:v', 'copy', '-c:a', 'aac', output_path], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
        print(f"Audio reencoded successfully: {output_path}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error reencoding audio: {e}")
        return False

def reencode_video(input_path, output_path):
    try:
        subprocess.run([os.path.expanduser('~')+'/zsprundir/bin/ffmpeg', '-i', input_path, '-v', 'quiet', '-c:v', 'libx264', '-c:a', 'aac', output_path], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
        print(f"Video reencoded successfully: {output_path}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error reencoding video: {e}")
        return False

def fix_av_sync(input_path, output_path):
    try:
        subprocess.run([os.path.expanduser('~')+'/zsprundir/bin/ffmpeg', '-i', input_path, '-v', 'quiet', '-async', '1', output_path], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
        print(f"AV sync fixed successfully: {output_path}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error fixing AV sync: {e}")
        return False

def check_and_fix_media_file(file_path):
    output = get_ffprobe_output(file_path)
    if output is None:
        return

    timescale_issue = check_timescale(file_path)
    corrupt_header = check_corrupt_header(file_path)
    av_sync_issue = check_av_sync(file_path)
    dropped_frames_issue = check_dropped_frames(file_path)
    aac_audi_issue = check_for_aac_audio(file_path)

    print(f": {timescale_issue}")
    print(f": {corrupt_header}")
    print(f": {av_sync_issue}")
    print(f": {dropped_frames_issue}")
    print(f": {aac_audi_issue}")

    if timescale_issue or corrupt_header or av_sync_issue or dropped_frames_issue or aac_audi_issue:
        base, ext = os.path.splitext(file_path)
        output_path = f"{base}_fixed{ext}"
        success = True

        if timescale_issue:
            print(f"......")
            success &= repackage_video(file_path, output_path)

        if corrupt_header:
            print(f"......")
            success &= repackage_video(file_path, output_path)

        if av_sync_issue:
            print(f"......")
            success &= fix_av_sync(file_path, output_path)

        if dropped_frames_issue:
            print(f"......")
            success &= reencode_video(file_path, output_path)

        # Check if the file contains AAC audio
        if aac_audi_issue:
            print(f"......")
            success &= reencode_audio(file_path, output_path)

        if success:
            if os.path.exists(output_path):
                os.replace(output_path, file_path)
                print(f": {output_path}")
                print(f": {output_path} -> {file_path}")
        else:
            print(f": {file_path}")


def files(curr_dir = '.', ext = '*.exe'):
    """"""
    for i in glob.glob(os.path.join(curr_dir, ext)):
        yield i

def all_files(rootdir, ext):
    """"""
    for name in os.listdir(rootdir):
        if os.path.isdir(os.path.join(rootdir, name)):
            try:
                for i in all_files(os.path.join(rootdir, name), ext):
                    yield i
            except:
                pass
    for i in files(rootdir, ext):
        yield i

def remove_files(rootdir, ext, show = False):
    """rootdir"""
    #remove_files('.', '*.exe', show = True)
    for i in files(rootdir, ext):
        if show:
            print(" %s" % i)
        os.remove(i)

def remove_all_files(rootdir, ext, show = False):
    """rootdir"""
    #remove_all_files('.', '*.o', show = True)
    for i in all_files(rootdir, ext):
        if show:
            print(" %s" % i)
        os.remove(i)
def detect_file_encoding(file_path):
    try:
        #  enca 
        #result = subprocess.run(['enca', '-L', 'zh', file_path], capture_output=True, text=True)
        result = subprocess.getoutput(f'enca {file_path}|head -1')
        #  enca 
        encoding = result.split(';')[1].strip().lower()
        #encoding = result.strip().lower()
        #print(f"PPPPPPPPPPPPPPPPPPPP:{encoding}")
        if encoding:
            return encoding
        return None
    except Exception as e:
        print(f"Error detecting encoding: {e}")
        return None

def convert_to_utf8(file_path):
    encoding = detect_file_encoding(file_path)
    if encoding is None:
        print(f"Could not detect encoding for {file_path}.")
        return
    if encoding == 'utf-8':
        return
    print(f"Detected encoding: {encoding}")
    with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
        content = f.read()
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"File {file_path} has been converted to UTF-8 encoding.")

def read_output0(pipe, output_type, output_queue):
    """线程函数：读取管道输出并存入队列"""
    try:
        for line in iter(pipe.readline, ''):
            output_queue.put((output_type, line.rstrip('\n')))
    finally:
        pipe.close()

def process_output0(cmd, shell=False):
    """
    执行命令并实时输出 stdout/stderr。

    :param cmd: 命令（字符串或列表）
    :param shell: 是否使用 shell 执行
    :raises Exception: 命令执行失败时抛出
    """
    process = None
    try:
        # 启动子进程
        process = subprocess.Popen(
            cmd,
            stdin=None,
            shell=shell,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,  # 行缓冲
        )

        # 创建队列存储输出（线程安全）
        output_queue = Queue()

        # 启动读取线程
        stdout_thread = threading.Thread(
            target=read_output0,
            args=(process.stdout, '[stdout]', output_queue),
            daemon=True,
        )
        stderr_thread = threading.Thread(
            target=read_output0,
            args=(process.stderr, '[stderr]', output_queue),
            daemon=True,
        )
        stdout_thread.start()
        stderr_thread.start()

        # 实时打印输出
        def print_output():
            while True:
                try:
                    output_type, line = output_queue.get(timeout=0.1)
                    write_string(f"{output_type}: {line}\n")
                except Empty:
                    if not (stdout_thread.is_alive() or stderr_thread.is_alive()):
                        break

        print_output()

        # 等待子进程结束
        process.wait()
        # 检查返回码
        if process.returncode != 0:
            raise Exception(
                f"命令执行失败，返回码: {process.returncode}\n"
                f"命令: {cmd}"
            )
        write_string("[成功] 命令执行完成\n")
        return process.returncode

    except Exception as e:
        return e
        raise Exception(f"命令执行异常: {e}")
    finally:
        if process:
            process.stdout.close()
            process.stderr.close()

#process_output(["ls", "-l"])
#try:
#    process_output([
#        "ffmpeg",
#        "-i", "input.mp4",
#        "-c:v", "libx264",
#        "output.mp4"
#    ])
#except Exception as e:
#    print(f"错误: {e}")
def process_output(cmd, shell=False):
    """执行命令并实时输出 stdout/stderr，最后返回 (returncode, stderr)

    返回: (returncode: int, stderr: str)
    """
    process = None
    stderr_lines = []

    try:
        process = subprocess.Popen(
            cmd,
            shell=shell,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,          # 启用文本模式
            #encoding='latin-1', # 强制指定编码
            encoding='utf-8', # 强制指定编码
            errors='replace',   # 替换非法字符
            bufsize=1,         # 行缓冲生效
        )

        output_queue = Queue()

        def read_output(pipe, output_type, output_queue, collect_list=None):
            try:
                # 直接读取字符串，无需手动解码
                for line in iter(pipe.readline, ''):  # 注意结束符是空字符串 ''
                    line = line.rstrip('\n')
                    output_queue.put((output_type, line))
                    if collect_list is not None:
                        collect_list.append(line)
            finally:
                pipe.close()

        # 启动线程（其他部分保持不变）
        stdout_thread = threading.Thread(
            target=read_output,
            args=(process.stdout, '[ffmpeg]', output_queue),
            daemon=True
        )
        stderr_thread = threading.Thread(
            target=read_output,
            args=(process.stderr, '[ffmpeg]', output_queue, stderr_lines),
            daemon=True
        )

        stdout_thread.start()
        stderr_thread.start()

        # 实时打印输出（保持不变）
        def print_output():
            while True:
                try:
                    output_type, line = output_queue.get(timeout=0.1)
                    write_string(f"{output_type}: {line}\n")
                except Empty:
                    if not (stdout_thread.is_alive() or stderr_thread.is_alive()):
                        break
                #time.sleep(1)  # 延时1秒，控制输出间隔

        print_output()

        process.wait()
        stdout_thread.join(timeout=1.0)
        stderr_thread.join(timeout=1.0)

        return process.returncode, ''.join(stderr_lines)

    except Exception as e:
        raise Exception(f"命令执行异常: {e}")
    finally:
        if process:
            process.stdout.close()
            process.stderr.close()

def process_outputbak(cmd, shell=False):
    """执行命令并实时输出 stdout/stderr，最后返回 (returncode, stderr)

    返回: (returncode: int, stderr: str)
    """
    process = None
    stderr_lines = []

    try:
        process = subprocess.Popen(
            cmd,
            shell=shell,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,  # 行缓冲
        )

        output_queue = Queue()

        def read_output(pipe, output_type, output_queue, collect_list=None):
            try:
                for line in iter(pipe.readline, ''):
                    output_queue.put((output_type, line.rstrip('\n')))
                    if collect_list is not None:
                        collect_list.append(line)
            finally:
                pipe.close()

        # 启动线程
        stdout_thread = threading.Thread(
            target=read_output,
            args=(process.stdout, '[ffmpeg]', output_queue),
            daemon=True
        )
        stderr_thread = threading.Thread(
            target=read_output,
            args=(process.stderr, '[ffmpeg]', output_queue, stderr_lines),
            daemon=True
        )

        stdout_thread.start()
        stderr_thread.start()

        # 实时打印输出
        def print_output():
            while True:
                try:
                    output_type, line = output_queue.get(timeout=0.1)
                    #result = re.sub(r'\s+', '', line)
                    write_string(f"{output_type}: {line}\n")
                except Empty:
                    # 检查线程是否都已完成
                    if not (stdout_thread.is_alive() or stderr_thread.is_alive()):
                        break

        print_output()

        # 等待进程结束
        process.wait()

        # 确保线程完成（关键修复点）
        stdout_thread.join(timeout=1.0)  # 设置合理的超时时间
        stderr_thread.join(timeout=1.0)

        return process.returncode, ''.join(stderr_lines)

    except Exception as e:
        raise Exception(f"命令执行异常: {e}")
    finally:
        if process:
            process.stdout.close()
            process.stderr.close()

## 调用 process_output 并获取 stderr
#try:
#    returncode, stderr = process_output(cmd, shell=False)
#
#    if returncode not in variadic(expected_retcodes):
#        self.write_debug(stderr)
#        raise FFmpegPostProcessorError(stderr.strip().splitlines()[-1])
#
#    for out_path, _ in output_path_opts:
#        if out_path:
#            self.try_utime(out_path, oldest_mtime, oldest_mtime)
#
#    return stderr  # 返回 stderr
#
#except Exception as e:
#    self.write_debug(str(e))
#    raise FFmpegPostProcessorError(str(e))