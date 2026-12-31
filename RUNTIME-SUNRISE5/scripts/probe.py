#!/usr/bin/env python3
"""Probe video metadata without printing the camera URL to the terminal."""
import configparser
import json
import subprocess
import sys
from pathlib import Path

config = configparser.ConfigParser(interpolation=None)
config.read(sys.argv[1])
url = config['video']['rtsp_url']
# ffprobe reads its URL from argv. Keep stderr private and only report video metadata.
try:
    probe = subprocess.run([
        'ffprobe', '-v', 'error', '-rtsp_transport', 'tcp', '-select_streams', 'v:0',
        '-show_entries', 'stream=codec_name,width,height', '-of', 'json', url,
    ], capture_output=True, timeout=12, check=True)
    stream = json.loads(probe.stdout)['streams'][0]
    if stream['codec_name'] not in ('h264', 'hevc') or not stream['width'] or not stream['height']:
        raise ValueError()
except (subprocess.SubprocessError, OSError, ValueError, KeyError, IndexError):
    sys.exit(f"{Path(sys.argv[1]).stem} 无法读取 H.264/H.265 流，请检查 ffprobe、网络和摄像头配置")
print(Path(sys.argv[1]).stem, stream)
