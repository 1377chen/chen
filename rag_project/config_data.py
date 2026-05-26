# 知识库配置
import os
from pathlib import Path

# 项目根目录
PROJECT_DIR = Path(__file__).parent

# 数据目录
DATA_DIR = PROJECT_DIR / "data"

# MD5记录文件路径
MD5_PATH = PROJECT_DIR / "md5_records.txt"

# 确保目录存在
DATA_DIR.mkdir(exist_ok=True)
