# 文件批处理工具箱

在日常工作中，文件管理是最高频的重复劳动——客户发来的照片命名混乱需要统一整理，磁盘里一堆重复文件占着空间找起来又费眼，Excel 和 CSV 来回倒腾格式，图片太大要批量压缩上传。这个工具箱把四个最常见的文件处理需求写成独立命令，一次安装到处用。每个功能都经过实际场景验证，代码结构清晰，可直接跑也可按需修改接入其他项目。

## 功能清单

| 命令 | 做什么 | 典型场景 |
|------|--------|---------|
| `rename` | 批量重命名 | 照片加序号、删文件名中的广告词、按日期整理 |
| `compress` | 批量压缩图片 | 照片太大要缩小体积，限制尺寸方便上传 |
| `convert` | 格式互转 | Excel→CSV、CSV→Excel、JSON→CSV |
| `dupes` | 查找重复文件 | 清理磁盘空间，找出重复照片/文档 |

## 使用示例

### 批量重命名

```bash
# 按序号重命名，三位补零
python file_boss.py rename ./photos 旅行_{n:03}

# 删除文件名中的"副本"
python file_boss.py rename ./docs 副本|

# 加日期前缀
python file_boss.py rename ./reports {date}_{name}
```

### 图片压缩

```bash
# 压缩质量70，输出到新文件夹
python file_boss.py compress ./photos 70

# 加尺寸限制，宽度超1200等比缩放
python file_boss.py compress ./photos 70 1200
```

### 格式转换

```bash
# Excel 批量转 CSV
python file_boss.py convert ./reports csv

# CSV 转 Excel
python file_boss.py convert ./data xlsx
```

### 重复文件查找

```bash
python file_boss.py dupes ./downloads

# 输出：
# 发现 3 组重复文件:
#   [1] MD5: a1b2c3d4... | 大小: 2.15MB | 浪费: 4.30MB
#       D:/downloads/photo.jpg
#       D:/downloads/photo (1).jpg
#       D:/downloads/photo (2).jpg
```

## 开发背景

日常工作中反复遇到这些需求：
- 客户发来的照片文件名混乱，需要统一整理
- 网盘上传有大小限制，需要批量压缩但不损画质
- 处理的数据格式多样，CSV/Excel/JSON 来回倒
- 磁盘里一堆重复文件占空间，手动找又费眼

把每个需求写成独立命令，一次安装到处用。

## 技术栈

Python 3.9+ · Pillow · Pandas · OpenPyXL · MD5 去重
