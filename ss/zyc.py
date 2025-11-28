import os
import sys
import re
import subprocess
import threading
from yt_dlp.postprocessor import PostProcessor
#from yt_dlp.postprocessor.ffmpeg import (FFmpegPostProcessor,FFmpegEmbedSubtitlePP,FFmpegConcatPP)
from .ffmpeg import FFmpegPostProcessor, FFmpegEmbedSubtitlePP,FFmpegConcatPP
from yt_dlp.utils import (PostProcessingError,prepend_extension)
from ..utils.zplayer import (
    get_video_duration,
    getvideowh,
    detect_file_encoding,
    convert_to_utf8,
)
#/Users/tony/zsprundir/bin/yt-dlp 'https://www.youtube.com/watch?v=U-9VvdChGYE' --use-postprocessor Zych265PP --cookies-from-browser chrome

#/Users/tony/zsprundir/bin/yt-dlp 'https://www.youtube.com/watch?v=U-9VvdChGYE' --downloader '/Users/tony/zsprundir/bin/aria2c' --downloader-args 'aria2c:-x 16 -s 16 -k 4M -L /Users/tony/zsprundir/zsp_p_ce3610f5da942f0f81c6e6747feb9727.txt' --merge-output-format mp4 --use-postprocessor ZyaddassPP --ASS "/Users/tony/video/1.srt" --cookies-from-browser chrome

#/Users/tony/zsprundir/bin/yt-dlp 'https://www.youtube.com/watch?v=U-9VvdChGYE' --downloader '/Users/tony/zsprundir/bin/aria2c' --downloader-args 'aria2c:-x 16 -s 16 -k 4M -L /Users/tony/zsprundir/zsp_p_ce3610f5da942f0f81c6e6747feb9727.txt' --merge-output-format mp4 --use-postprocessor ZycaddptPP -V "/Users/tony/video/3840-2160-add.mp4" --ASS '/Users/tony/video/1.srt' --cookies-from-browser chrome

# /Users/tony/zsprundir/bin/yt-dlp 'https://www.youtube.com/watch?v=U-9VvdChGYE' --downloader '/Users/tony/zsprundir/bin/aria2c' --downloader-args 'aria2c:-x 16 -s 16 -k 4M -L /Users/tony/zsprundir/zsp_p_ce3610f5da942f0f81c6e6747feb9727.txt' --merge-output-format mp4 --use-postprocessor ZyaddvPP -V "/Users/tony/video/2160-4.mp4" --cookies-from-browser chrome

class Zych265PP(PostProcessor):
    """将视频转码为 H.265 格式的后处理器"""
    def __init__(self, downloader=None, **kwargs):
        super().__init__(downloader)
        self.ffmpeg = FFmpegPostProcessor(downloader)

        # 获取命令行参数
        if hasattr(self, '_downloader') and hasattr(self._downloader, 'params'):
            self.params = self._downloader.params
        else:
            self.params = {}

    def run(self, info):
        # 获取下载的视频文件路径
        filepath = info.get('filepath')
        if not filepath:
            raise PostProcessingError('未找到视频文件路径')

        # 检查文件是否存在
        if not os.path.exists(filepath):
            raise PostProcessingError(f'文件不存在: {filepath}')

        # 获取 -P 参数的值（输出目录）
        #if self.get_param('addpt'):
        #if self.get_param('h265'):
        #addvideo = self.get_param('addvideo')
        #addass = self.get_param('addass')
        #binlocation = self.get_param('ffmpeg_location', self._ffmpeg_location.get())
        output_directory = self.params.get('-P') or self.params.get('paths', {}).get('home')
        if output_directory:
            self.to_screen(f'输出目录: {output_directory}')

        # 设置输出文件名
        base, ext = os.path.splitext(filepath)
        output_filepath = f'{base}_h265.mp4'  # 强制输出为 .mp4 格式

        # 构建 FFmpeg 参数
        ffmpeg_opts = [
            '-c:v', 'libx265',       # 视频编码器为 H.265
            '-c:a', 'copy',          # 音频流直接复制，不重新编码
            '-movflags','+faststart',
            '-fflags', '+genpts',
            '-preset', 'fast', # 编码质量预设（fast, medium, slow 等）
            '-hide_banner','-y',
            '-loglevel', 'quiet',
            '-stats',
        ]

        try:
            self.ffmpeg.run_ffmpeg(filepath, output_filepath, ffmpeg_opts)
        except Exception as e:
            raise PostProcessingError(f'FFmpeg 转码失败: {e}')

        # 删除原始文件
        self.to_screen(f'正在删除原始文件: {filepath}')
        os.remove(filepath)

        # 将转码后的文件重命名为原始文件名
        self.to_screen(f'正在重命名文件: {output_filepath} -> {filepath}')
        os.rename(output_filepath, filepath)

        # 更新文件路径信息
        info['filepath'] = filepath
        self.to_screen(f'转码完成: {filepath}')

        return [], info

#class ZycaddptPP(PostProcessor):
class ZycaddptPP(FFmpegPostProcessor):
    """添加视频和字幕的后处理器"""
    def __init__(self, downloader=None, **kwargs):
        #super().__init__(downloader)
        FFmpegPostProcessor.__init__(self, downloader)
        self.ffmpeg = FFmpegPostProcessor(downloader)
        # 获取 ffprobe 路径
        self.ffprobe_cmd = self._get_ffprobe_path()
        self.subcmd = ZyaddassPP(downloader)
        self.addvcmd = ZyaddvPP(downloader)

        # 获取命令行参数
        if hasattr(self, '_downloader') and hasattr(self._downloader, 'params'):
            self.params = self._downloader.params
        else:
            self.params = {}

        #self.addvideo = self.get_param('addvideo') or os.path.expanduser('~/zsprundir/source/logo.mp4')
        #self.addass = self.get_param('addass') or os.path.expanduser('~/zsprundir/source/zsp.ass')

        self.addvideo = self.get_param('addvideo')
        self.addass = self.get_param('addass')



    def _get_ffprobe_path(self):
        """
        获取 ffprobe 的路径。
        如果用户指定了 ffmpeg_location，则从该路径推断 ffprobe 的路径。
        否则，默认使用系统路径中的 ffprobe。
        """
        # 使用 self._downloader 而不是 self.downloader
        ffmpeg_location = self._downloader.params.get('ffmpeg_location')
        if ffmpeg_location:
            # 如果 ffmpeg_location 是一个目录，则拼接 ffprobe 的路径
            if os.path.isdir(ffmpeg_location):
                return os.path.join(ffmpeg_location, 'ffprobe')
            # 如果 ffmpeg_location 是 ffmpeg 的可执行文件路径，则推断 ffprobe 的路径
            elif os.path.isfile(ffmpeg_location):
                return os.path.join(os.path.dirname(ffmpeg_location), 'ffprobe')
        # 默认使用系统路径中的 ffprobe
        return 'ffprobe'

    def run(self, info):

        filepath = info.get('filepath')
        if not filepath:
            raise PostProcessingError('未找到视频文件路径')

        if not os.path.exists(filepath):
            raise PostProcessingError(f'文件不存在: {filepath}')

        if self.addvideo is None:
            return self.subcmd.run(info)

        if self.addass is None:
            return self.addvcmd.run(info)

        if not os.path.exists(self.addvideo):
            raise PostProcessingError(f'添加的视频文件不存在: {self.addvideo}')

        if not os.path.exists(self.addass):
            raise PostProcessingError(f'添加的字幕文件不存在: {self.addass}')

        if os.path.splitext(self.addass)[1].lower() != '.ass':
            asstempfile = os.path.expanduser('~')+'/zsprundir/source/temp.ass'
            if os.path.exists(asstempfile):os.remove(asstempfile)
            convert_to_utf8(self.addass)
            subprocess.run(os.path.expanduser('~')+'/zsprundir/bin/ffmpeg -v quiet -y -i "'+self.addass+'" "'+asstempfile+'"', stdin=None, shell=True)
            #with open(asstempfile, 'r', encoding='utf-8') as m:
            encoding = detect_file_encoding(asstempfile)
            with open(asstempfile, 'r', encoding=encoding, errors='ignore') as file:
                lines = file.readlines()

            with open(asstempfile, 'w', encoding='utf-8') as file:
                for line in lines:
                    if line.startswith('Style:'):
                        line = 'Style: Default,华康新综艺W7(P),16,&Hffffff,&Hffffff,&H0,&H0,0,0,0,0,100,100,0,0,1,0.5,0,8,10,10,10,1'
                    else:
                        line = re.sub(r"{\\fn.*?}{\\an8}", "", line)
                        line = re.sub(r"{\\fn}", "", line)
                        line = re.sub(r"{\\an8}", "", line)
                        line = re.sub(r"\\N", r"\\N\\n\\N\\n", line)
                    file.write(line)
            self.addass = asstempfile

        output_directory = self.params.get('-P') or self.params.get('paths', {}).get('home')
        if output_directory:
            self.to_screen(f'输出目录: {output_directory}')

        dimensions=getvideowh(f'{filepath}')
        if dimensions:
            mywidth, myheight = dimensions
        else:
            mywidth=1920
            myheight=1080
        mywidth=str(mywidth).strip()
        myheight=str(myheight).strip()
        myaddfilename = os.path.expanduser('~')+"/zsprundir/source/"+mywidth+"-"+myheight+"-add.mp4"
        subprocess.run(os.path.expanduser('~')+'/zsprundir/bin/ffmpeg -v quiet -i "'+self.addvideo+'" -y -c:v libx264 -vf scale='+mywidth+':'+myheight+' "'+myaddfilename+'"', stdin=None, shell=True)
        self.addvideo = myaddfilename

        if self.get_param('h265'):
            v_codec = "libx265"
        else:
            v_codec = "libx264"


        # 设置输出文件名
        base, ext = os.path.splitext(filepath)
        output_filepath = f'{base}_with_added.mp4'

        self.to_screen(f'addvideo: {self.addvideo}')
        self.to_screen(f'addass: {self.addass}')

        # 构建 FFmpeg 参数
        ffmpeg_opts = [
            '-vf',f'movie={self.addvideo},colorkey=0x000000:0.01:1[wm];[i][wm]overlay=0:0,subtitles={self.addass}',
            #'-vf',f'movie={self.addvideo},colorkey=0x000000:0.01:1[wm];[i][wm]overlay=0:0,subtitles={self.addass}:force_style=\'FontName=华康新综艺W7(P),FontSize=16,PrimaryColour=&HFFFFFF,SecondaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=1,Outline=0.5,Shadow=0.5,Encoding=1\'',
            '-c:v', f'{v_codec}',      # 重新编码视频流
            '-c:a', 'copy',         # 复制音频流
            '-movflags','+faststart',
            '-fflags', '+genpts',
            '-hide_banner','-y',
            '-loglevel', 'quiet',
            '-stats',
        ]

        try:
            self.ffmpeg.run_ffmpeg(filepath, output_filepath, ffmpeg_opts)
        except Exception as e:
            raise PostProcessingError(f'FFmpeg 处理失败: {e}')

        # 删除原始文件
        self.to_screen(f'正在删除原始文件: {filepath}')
        os.remove(filepath)

        # 将输出文件重命名为原始文件名
        self.to_screen(f'正在重命名文件: {output_filepath} -> {filepath}')
        os.rename(output_filepath, filepath)

        # 更新文件路径信息
        info['filepath'] = filepath
        self.to_screen(f'处理完成: {filepath}')

        return [], info

class ZyaddvPP(PostProcessor):
    """添加视频的后处理器"""
    def __init__(self, downloader=None, **kwargs):
        super().__init__(downloader)
        self.ffmpeg = FFmpegPostProcessor(downloader)
        # 获取 ffprobe 路径
        self.ffprobe_cmd = self._get_ffprobe_path()

        # 获取命令行参数
        if hasattr(self, '_downloader') and hasattr(self._downloader, 'params'):
            self.params = self._downloader.params
        else:
            self.params = {}

        self.addvideo = self.get_param('addvideo') or os.path.expanduser('~/zsprundir/source/logo.mp4')

    def _get_ffprobe_path(self):
        """
        获取 ffprobe 的路径。
        如果用户指定了 ffmpeg_location，则从该路径推断 ffprobe 的路径。
        否则，默认使用系统路径中的 ffprobe。
        """
        # 使用 self._downloader 而不是 self.downloader
        ffmpeg_location = self._downloader.params.get('ffmpeg_location')
        if ffmpeg_location:
            # 如果 ffmpeg_location 是一个目录，则拼接 ffprobe 的路径
            if os.path.isdir(ffmpeg_location):
                return os.path.join(ffmpeg_location, 'ffprobe')
            # 如果 ffmpeg_location 是 ffmpeg 的可执行文件路径，则推断 ffprobe 的路径
            elif os.path.isfile(ffmpeg_location):
                return os.path.join(os.path.dirname(ffmpeg_location), 'ffprobe')
        # 默认使用系统路径中的 ffprobe
        return 'ffprobe'

    def run(self, info):
        filepath = info.get('filepath')
        if not filepath:
            raise PostProcessingError('未找到视频文件路径')

        if not os.path.exists(filepath):
            raise PostProcessingError(f'文件不存在: {filepath}')

        if not os.path.exists(self.addvideo):
            raise PostProcessingError(f'添加的视频文件不存在: {self.addvideo}')

        output_directory = self.params.get('-P') or self.params.get('paths', {}).get('home')
        if output_directory:
            self.to_screen(f'输出目录: {output_directory}')

        dimensions=getvideowh(f'{filepath}')
        if dimensions:
            mywidth, myheight = dimensions
        else:
            mywidth=1920
            myheight=1080
        mywidth=str(mywidth).strip()
        myheight=str(myheight).strip()
        myaddfilename = os.path.expanduser('~')+"/zsprundir/source/"+mywidth+"-"+myheight+"-add.mp4"
        subprocess.run(os.path.expanduser('~')+'/zsprundir/bin/ffmpeg -v quiet -i "'+self.addvideo+'" -y -c:v libx264 -vf scale='+mywidth+':'+myheight+' "'+myaddfilename+'"', stdin=None, shell=True)
        self.addvideo = myaddfilename

        if self.get_param('h265'):
            v_codec = "libx265"
        else:
            v_codec = "libx264"

        # 设置输出文件名
        base, ext = os.path.splitext(filepath)
        output_filepath = f'{base}_with_added.mp4'

        ## 构建 FFmpeg 参数
        ffmpeg_opts = [
            '-vf',f'movie={self.addvideo},colorkey=0x000000:0.01:1[wm];[i][wm]overlay=0:0',
            #'-vf',f'movie={self.addvideo},colorkey=0x000000:0.01:1[wm];[i][wm]overlay=0:0,subtitles={self.addass}:force_style=\'FontName=华康新综艺W7(P),FontSize=16,PrimaryColour=&HFFFFFF,SecondaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=1,Outline=1.5,Shadow=1.5,Encoding=1\'',
            '-c:v', f'{v_codec}',      # 重新编码视频流
            '-c:a', 'copy',         # 复制音频流
            '-movflags','+faststart',
            '-fflags', '+genpts',
            '-preset', 'fast', # 编码质量预设（fast, medium, slow 等）
            '-hide_banner','-y',
            '-loglevel', 'quiet',
            '-stats',
        ]

        # 调用 FFmpeg 进行处理
        self.to_screen(f'正在添加视频: {filepath}')
        #self.to_screen(f'FFmpeg 命令: ffmpeg {" ".join(ffmpeg_opts)}')
        try:
            self.ffmpeg.run_ffmpeg(filepath, output_filepath, ffmpeg_opts)
        except Exception as e:
            raise PostProcessingError(f'FFmpeg 处理失败: {e}')

        # 删除原始文件
        self.to_screen(f'正在删除原始文件: {filepath}')
        os.remove(filepath)

        # 将输出文件重命名为原始文件名
        self.to_screen(f'正在重命名文件: {output_filepath} -> {filepath}')
        os.rename(output_filepath, filepath)

        # 更新文件路径信息
        info['filepath'] = filepath
        self.to_screen(f'处理完成: {filepath}')

        return [], info

class ZyaddassPP(PostProcessor):
    """添加字幕的后处理器"""
    def __init__(self, downloader=None, **kwargs):
        super().__init__(downloader)
        self.ffmpegsub = FFmpegEmbedSubtitlePP(downloader, already_have_subtitle=True)

        # 获取命令行参数
        if hasattr(self, '_downloader') and hasattr(self._downloader, 'params'):
            self.params = self._downloader.params
        else:
            self.params = {}

        #self.addvideo = self.get_param('addvideo') or os.path.expanduser('~/zsprundir/source/logo.mp4')
        self.addass = self.get_param('addass') or os.path.expanduser('~/zsprundir/source/zsp.ass')

    def run(self, info):
        # 确保 info 是一个字典
        if not isinstance(info, dict):
            raise PostProcessingError(f'info 参数必须是字典，实际类型: {type(info)}')

        filepath = info.get('filepath')
        if not filepath:
            raise PostProcessingError('未找到视频文件路径')

        if not os.path.exists(filepath):
            raise PostProcessingError(f'文件不存在: {filepath}')

        if not os.path.exists(self.addass):
            raise PostProcessingError(f'添加的字幕文件不存在: {self.addass}')

        if os.path.splitext(self.addass)[1].lower() != '.ass':
            asstempfile = os.path.expanduser('~')+'/zsprundir/source/temp.ass'
            if os.path.exists(asstempfile):os.remove(asstempfile)
            convert_to_utf8(self.addass)
            subprocess.run(os.path.expanduser('~')+'/zsprundir/bin/ffmpeg -v quiet -y -i "'+self.addass+'" "'+asstempfile+'"', stdin=None, shell=True)
            #with open(asstempfile, 'r', encoding='utf-8') as m:
            encoding = detect_file_encoding(asstempfile)
            with open(asstempfile, 'r', encoding=encoding, errors='ignore') as file:
                lines = file.readlines()

            with open(asstempfile, 'w', encoding='utf-8') as file:
                for line in lines:
                    if line.startswith('Style:'):
                        line = 'Style: Default,华康新综艺W7(P),16,&Hffffff,&Hffffff,&H0,&H0,0,0,0,0,100,100,0,0,1,0.5,0,8,10,10,10,1'
                    else:
                        line = re.sub(r"{\\fn.*?}{\\an8}", "", line)
                        line = re.sub(r"{\\fn}", "", line)
                        line = re.sub(r"{\\an8}", "", line)
                        line = re.sub(r"\\N", r"\\N\\n\\N\\n", line)
                    file.write(line)
            self.addass = asstempfile

        # 获取视频文件的扩展名
        _, ext = os.path.splitext(filepath)
        ext = ext.lower().lstrip('.')  # 转换为小写并去掉点

        # 获取字幕文件的后缀名
        _, subtitle_ext = os.path.splitext(self.addass)
        subtitle_ext = subtitle_ext.lower().lstrip('.')  # 转换为小写并去掉点

        # 设置字幕信息
        info['requested_subtitles'] = {
            'zh': {  # 使用 'default' 作为语言代码
                'ext': subtitle_ext,  # 字幕格式
                'filepath': self.addass,  # 字幕文件路径
                'name': '中文',  # 字幕名称（可选）
            }
        }

        # 设置视频扩展名
        info['ext'] = ext

        # 调用 FFmpegEmbedSubtitlePP 嵌入字幕
        self.to_screen(f'正在添加字幕: {self.addass}')
        try:
            self.ffmpegsub.run(info)
        except Exception as e:
            raise PostProcessingError(f'嵌入字幕失败: {e}')

        # 更新文件路径信息
        info['filepath'] = filepath
        self.to_screen(f'处理完成: {filepath}')

        return [], info



