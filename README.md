# 文件批处理工具箱

Windows 桌面文件批处理利器，一行命令搞定批量操作。

## 功能

| 命令 | 描述 | 示例 |
|------|------|------|
| `rename` | 批量重命名 | 序号重排、日期前缀、关键词替换 |
| `compress` | 图片批量压缩 | 按质量压缩、限制尺寸，自动建输出文件夹 |
| `convert` | 文件格式转换 | xlsx↔csv、json→csv |
| `dupes` | 重复文件查找 | MD5 精确比对，显示可释放空间 |

## 快速开始

```bash
pip install Pillow pandas openpyxl
python file_boss.py
```

## 使用示例

```bash
# 按序号重命名
python file_boss.py rename ./photos 旅行_{n:03}

# 删除文件名中的"副本"
python file_boss.py rename ./docs 副本|

# 压缩图片，质量70，最大宽度1200
python file_boss.py compress ./images 70 1200

# Excel 转 CSV
python file_boss.py convert ./reports csv

# 查找重复文件
python file_boss.py dupes ./downloads
```

## 技术栈

Python · Pillow · Pandas · OpenPyXL · MD5 去重
