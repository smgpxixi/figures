"""核对归档清单与当前文件，退出码 0 表示全部匹配。"""
import argparse
import json
from pathlib import Path

from figrecipes.export import _digest


def check(manifest, code_root, input_dir):
    record = json.loads(manifest.read_text(encoding="utf-8"))
    problems = []
    groups = [("input_sha256", input_dir), ("output_sha256", manifest.parent),
              ("code_sha256", code_root)]
    for key, root in groups:
        for filename, expected in record[key].items():
            if not filename or filename != Path(filename).name or filename in (".", ".."):
                raise ValueError("清单仅接受不带目录的文件名")
            if key == "code_sha256" and filename != record["entry"]:
                root_for_file = root / "figrecipes"
            else:
                root_for_file = root
            path = root_for_file / filename
            if not path.is_file():
                problems.append(f"缺少文件 {filename}")
            elif _digest(path) != expected:
                problems.append(f"内容变化 {filename}")
    return problems


if __name__ == "__main__":
    home = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("--input-dir", type=Path, default=home / "examples")
    p.add_argument("--code-root", type=Path, default=home)
    args = p.parse_args()
    errors = check(args.manifest, args.code_root, args.input_dir)
    if errors:
        raise SystemExit("\n".join(errors))
    print("清单中的代码、输入与成图均匹配")
