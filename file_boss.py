"""
文件批处理工具箱
================

一键搞定 Windows 文件日常操作：批量重命名、图片压缩、格式转换、重复查找。

GitHub: https://github.com/chengnan12/file-boss

用法:
  python file_boss.py rename   <目录> <规则>   批量重命名
  python file_boss.py compress <目录> [质量]    图片压缩
  python file_boss.py convert  <目录> <格式>    格式转换
  python file_boss.py dupes    <目录>           查找重复文件
"""
import os
import sys
import hashlib
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict


def batch_rename(folder: str, pattern: str) -> int:
    """
    批量重命名
    支持模式:
      序号-{n}           → 序号-1.jpg, 序号-2.jpg ...
      日期-{date}-{n}    → 日期-20260617-1.jpg ...
      {name}             → 保留原名
      替换: old|new      → 把文件名中 'old' 替换为 'new'
    """
    folder = Path(folder)
    if not folder.is_dir():
        raise ValueError(f"目录不存在: {folder}")

    files = sorted(
        [f for f in folder.iterdir() if f.is_file()],
        key=lambda x: x.stat().st_mtime
    )

    if not files:
        print("目录为空。")
        return 0

    count = 0
    for i, f in enumerate(files, 1):
        ext = f.suffix
        stem = f.stem

        if "|" in pattern and "{" not in pattern:
            # 替换模式
            old, new = pattern.split("|", 1)
            new_name = stem.replace(old, new)
        else:
            # 模板模式
            new_name = pattern
            new_name = new_name.replace("{n}", str(i))
            new_name = new_name.replace("{n:02}", f"{i:02d}")
            new_name = new_name.replace("{n:03}", f"{i:03d}")
            new_name = new_name.replace("{date}", datetime.now().strftime("%Y%m%d"))
            new_name = new_name.replace("{name}", stem)
            new_name = new_name.replace("{ext}", ext[1:] if ext else "")
            new_name = new_name.replace("{time}", datetime.now().strftime("%H%M%S"))

        new_path = folder / f"{new_name}{ext}"

        if new_path == f:
            continue

        if new_path.exists():
            print(f"  [跳过] {f.name} → {new_path.name} (目标已存在)")
            continue

        os.rename(f, new_path)
        print(f"  [{count+1}] {f.name} → {new_path.name}")
        count += 1

    print(f"\n完成: {count}/{len(files)} 个文件已重命名")
    return count


def compress_images(folder: str, quality: int = 80, max_size: int = None) -> int:
    """
    批量压缩图片
    使用 PIL/Pillow 库对文件夹下所有图片进行压缩。

    参数:
        folder: 图片文件夹路径
        quality: JPEG 压缩质量 (1-100)，默认 80
        max_size: 最大宽度/高度（像素），超出时等比缩放
    """
    try:
        from PIL import Image
    except ImportError:
        print("请安装 Pillow: pip install Pillow")
        return 0

    folder = Path(folder)
    img_exts = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff", ".gif"}
    files = [f for f in folder.iterdir() if f.suffix.lower() in img_exts]

    if not files:
        print("未找到图片文件。")
        return 0

    output_dir = folder / f"compressed_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    output_dir.mkdir(exist_ok=True)

    total_before = 0
    total_after = 0
    count = 0

    for f in files:
        try:
            img = Image.open(f)
            original_size = f.stat().st_size
            total_before += original_size

            if max_size and (img.width > max_size or img.height > max_size):
                ratio = max_size / max(img.width, img.height)
                new_w, new_h = int(img.width * ratio), int(img.height * ratio)
                img = img.resize((new_w, new_h), Image.LANCZOS)

            if f.suffix.lower() in (".png", ".webp") and img.mode in ("RGBA", "P"):
                img = img.convert("RGBA")
                out_name = f.stem + ".png"
                img.save(output_dir / out_name, optimize=True)
            else:
                out_name = f.stem + ".jpg" if f.suffix.lower() != ".jpg" else f.name
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                img.save(output_dir / out_name, "JPEG", quality=quality, optimize=True)

            new_size = (output_dir / out_name).stat().st_size
            total_after += new_size
            ratio = (1 - new_size / original_size) * 100
            print(f"  [{count+1}] {f.name} → {out_name} (减小 {ratio:.0f}%)")
            count += 1

        except Exception as e:
            print(f"  [跳过] {f.name}: {e}")

    if count:
        saved = total_before - total_after
        saved_mb = saved / (1024 * 1024)
        print(f"\n完成: {count} 张图片 | 节省 {saved_mb:.1f}MB | 输出: {output_dir}")
    return count


def convert_files(folder: str, target_fmt: str) -> int:
    """
    批量文件格式转换
    目前支持:
      .xlsx → .csv
      .csv  → .xlsx
      .json → .csv

    参数:
        folder: 文件夹路径
        target_fmt: 目标格式（不带点），如 csv / xlsx / json
    """
    import pandas as pd

    folder = Path(folder)
    target_fmt = target_fmt.lstrip(".")

    format_map = {
        "xlsx_to_csv": (".xlsx", ".csv"),
        "csv_to_xlsx": (".csv", ".xlsx"),
        "json_to_csv": (".json", ".csv"),
    }

    key = None
    for k, (src_ext, dst_ext) in format_map.items():
        if target_fmt == dst_ext.lstrip("."):
            key = k
            break

    if not key:
        print(f"不支持的转换: → .{target_fmt}")
        print("支持: csv, xlsx (json→csv)")
        return 0

    src_ext, dst_ext = format_map[key]
    files = sorted([f for f in folder.iterdir() if f.suffix.lower() == src_ext])

    if not files:
        print(f"未找到 {src_ext} 文件。")
        return 0

    output_dir = folder / f"converted_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    output_dir.mkdir(exist_ok=True)
    count = 0

    for f in files:
        try:
            if src_ext == ".json":
                df = pd.read_json(f)
            else:
                df = pd.read_excel(f) if src_ext == ".xlsx" else pd.read_csv(f)

            out_name = f.stem + dst_ext
            out_path = output_dir / out_name

            if dst_ext == ".xlsx":
                df.to_excel(out_path, index=False)
            elif dst_ext == ".csv":
                df.to_csv(out_path, index=False, encoding="utf-8-sig")
            else:
                df.to_json(out_path, orient="records", force_ascii=False, indent=2)

            print(f"  [{count+1}] {f.name} → {out_name}")
            count += 1
        except Exception as e:
            print(f"  [跳过] {f.name}: {e}")

    print(f"\n完成: {count} 个文件 | 输出: {output_dir}")
    return count


def find_duplicates(folder: str) -> dict:
    """
    查找重复文件（基于 MD5 + 文件大小）
    返回分组后的重复文件列表。
    """
    folder = Path(folder)

    size_map = defaultdict(list)
    for f in folder.rglob("*"):
        if f.is_file():
            try:
                size_map[f.stat().st_size].append(f)
            except OSError:
                continue

    duplicates = defaultdict(list)
    scanned = 0

    for size, files in size_map.items():
        if len(files) < 2:
            continue

        hash_groups = defaultdict(list)
        for f in files:
            try:
                md5 = hashlib.md5(f.read_bytes()).hexdigest()
                hash_groups[md5].append(f)
                scanned += 1
            except (OSError, PermissionError):
                continue

        for md5, group in hash_groups.items():
            if len(group) > 1:
                duplicates[md5] = group

    return dict(duplicates)


def main():
    if len(sys.argv) < 3:
        print("=" * 50)
        print("  文件批处理工具箱")
        print("  github.com/chengnan12/file-boss")
        print("=" * 50)
        print()
        print("命令:")
        print("  rename    <目录> <规则>            批量重命名")
        print("  compress  <目录> [质量] [最大尺寸]  图片压缩")
        print("  convert   <目录> <目标格式>         格式转换")
        print("  dupes     <目录>                   查找重复文件")
        print()
        print("重命名规则示例:")
        print("  序号-{n:03}          → 序号-001.jpg")
        print("  照片_{date}_{n}      → 照片_20260617_1.jpg")
        print("  水印|               → 删除文件名中的"水印"")
        return

    cmd = sys.argv[1].lower()

    if cmd == "rename":
        folder = sys.argv[2]
        pattern = sys.argv[3] if len(sys.argv) > 3 else "{name}_{n:03}"
        batch_rename(folder, pattern)

    elif cmd == "compress":
        folder = sys.argv[2]
        quality = int(sys.argv[3]) if len(sys.argv) > 3 else 80
        max_size = int(sys.argv[4]) if len(sys.argv) > 4 else None
        compress_images(folder, quality, max_size)

    elif cmd == "convert":
        folder = sys.argv[2]
        target_fmt = sys.argv[3] if len(sys.argv) > 3 else "csv"
        convert_files(folder, target_fmt)

    elif cmd == "dupes":
        folder = sys.argv[2]
        result = find_duplicates(folder)
        if not result:
            print("未发现重复文件。")
            return

        total_waste = 0
        print(f"\n发现 {len(result)} 组重复文件:")
        for i, (md5, files) in enumerate(result.items(), 1):
            size_mb = files[0].stat().st_size / (1024 * 1024)
            waste = size_mb * (len(files) - 1)
            total_waste += waste
            print(f"\n  [{i}] MD5: {md5[:12]}... | 大小: {size_mb:.2f}MB | 浪费: {waste:.2f}MB")
            for f in files:
                print(f"      {f}")

        print(f"\n共可释放空间: {total_waste:.1f}MB")

    else:
        print(f"未知命令: {cmd}")


if __name__ == "__main__":
    main()
