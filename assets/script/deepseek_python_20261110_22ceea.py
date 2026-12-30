# -*- coding: utf-8 -*-
"""
合并当前目录下所有 JSON 剧本文件为一个 TXT。
用法：把本脚本放在包含 100001.json ~ 100009.json 的目录下，运行：
    python merge_script.py
输出：merged_script.txt
"""

import json
import glob
import re
import os

# 人名映射（不区分大小写）
NAME_MAP = {
    "nvzhuname": "女主",
    "jinglingname": "路琪",
    "nanzhuname": "苏子轩",
}


def replace_names(text: str) -> str:
    """把 {nvzhuName} 这类占位符替换成中文名"""
    return re.sub(
        r"\{(\w+)\}",
        lambda m: NAME_MAP.get(m.group(1).lower(), m.group(0)),
        text,
    )


def clean_text(text: str) -> str:
    """去掉 [show] [l] [hide] [cm] [wait=300] [color=ff0000] 等剧本标记"""
    text = re.sub(r"\[[^\]]*\]", "", text)
    # 轻微整理：多余空格合并
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def process_json(path: str):
    """解析单个 JSON，返回 (标题, 对话行列表)"""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    title = data.get("des", os.path.splitext(os.path.basename(path))[0])
    lines = []

    for exp in data.get("exps", []):
        if exp.get("key") != "text":
            continue

        para = exp.get("para", {})
        name = para.get("charaName", "") or ""
        text = para.get("text", "") or ""

        name = replace_names(name)
        text = replace_names(text)
        text = clean_text(text)

        if not text:
            continue

        if name:
            lines.append(f"{name}：{text}")
        else:
            lines.append(text)

    return title, lines


def main():
    files = sorted(glob.glob("*.json"))
    if not files:
        print("当前目录下没有 JSON 文件。")
        return

    output_lines = []

    for path in files:
        if os.path.isdir(path):
            continue

        title, lines = process_json(path)
        output_lines.append(f"==={title}===")
        output_lines.extend(lines)
        output_lines.append("")  # 剧情之间空一行

    out_path = "merged_script.txt"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))

    print(f"已合并 {len(files)} 个文件 -> {out_path}")


if __name__ == "__main__":
    main()