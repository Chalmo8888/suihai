"""从本仓库的 GitHub Release 恢复影片与制作工程。需要 Python 3.10 或更高版本。"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parent
INFO = ROOT / "发行"
CHUNK = 4 * 1024 * 1024


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for data in iter(lambda: f.read(CHUNK), b""):
            h.update(data)
    return h.hexdigest()


def inside(root, rel):
    """清单只允许使用仓库内的普通相对路径，不沿符号链接写入。"""
    path = PurePosixPath(rel)
    ensure(path.parts and not path.is_absolute() and "\\" not in rel and ":" not in rel,
           f"非法相对路径 {rel}")
    result = root
    for part in path.parts:
        ensure(part not in (".", "..", ".git") and not PureWindowsPath(part).is_reserved(),
               f"非法路径 {rel}")
        result = result / part
        ensure(not result.is_symlink() and not getattr(result, "is_junction", lambda: False)(),
               f"路径包含链接 {result}")
    ensure(result.resolve().is_relative_to(root), f"路径越界 {rel}")
    return result


def verify_file(path, info):
    ensure(path.is_file(), f"缺少文件 {path}")
    ensure(path.stat().st_size == info["size"] and digest(path) == info["sha256"],
           f"文件与发行版不同，已保留现有文件。请移到别处后再试。{path}")


def existing(path, info, verify):
    if verify or path.exists():
        verify_file(path, info)
        return True
    return False


def read_fixed(src, count):
    while count:
        b = src.read(min(CHUNK, count))
        if not b:
            raise EOFError("数据流提前结束")
        count -= len(b)
        yield b


def commit_file(dest, info, blocks):
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = dest.with_name(dest.name + ".tmp-" + os.urandom(6).hex())
    try:
        h = hashlib.sha256()
        with temp.open("xb") as f:
            for b in blocks:
                h.update(b)
                f.write(b)
            f.flush()
            os.fsync(f.fileno())
        ensure(temp.stat().st_size == info["size"] and h.hexdigest() == info["sha256"],
               f"校验失败 {dest.name}")
        ensure(not dest.exists(), f"目标已存在 {dest.name}")
        os.replace(temp, dest)
    finally:
        temp.unlink(missing_ok=True)


def fetch_piece(name, url, local, offset, length):
    """从本地分卷或 GitHub 读数据，服务器不支持断点时从本卷开头重读。"""
    if local:
        with inside(local, name).open("rb") as f:
            f.seek(offset)
            yield from read_fixed(f, length - offset)
        return
    headers = {"User-Agent": "FilmProject-Restore/1.0", "Accept-Encoding": "identity"}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    request = urllib.request.Request(url + urllib.parse.quote(name), headers=headers)
    with urllib.request.urlopen(request, timeout=120) as r:
        ensure(r.url.startswith("https://"), "下载重定向不是 HTTPS")
        if r.status == 206:
            ensure(r.headers.get("Content-Range", "").startswith(f"bytes {offset}-"),
                   "服务器返回的断点不匹配")
        else:
            ensure(r.status == 200, f"下载失败，状态码 {r.status}")
            if offset:
                for _ in read_fixed(r, offset):
                    pass
        yield from read_fixed(r, length - offset)


def transfer(info, dest, cache, url, local):
    """原地顺序合卷。重启时复核完整分卷，再从断点继续。"""
    if dest.exists():
        verify_file(dest, info)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    tmp = inside(cache, info["name"] + "." + info["sha256"][:16] + ".part")
    if tmp.exists():
        ensure(tmp.is_file() and tmp.stat().st_nlink == 1, "缓存必须是独立普通文件")
    total = info["size"]
    free = shutil.disk_usage(cache).free
    have = tmp.stat().st_size if tmp.exists() else 0
    ensure(free >= max(0, total - have), f"空间不足，还需 {(total-have)/1e9:.2f} GB")
    start = 0
    with tmp.open("r+b" if tmp.exists() else "x+b") as f:
        for part in info["parts"]:
            name, size = part["name"], part["size"]
            ensure(re.fullmatch(r"[a-z0-9][a-z0-9._-]+", name), "分卷名不合法")
            ensure(0 < size < 2**31, f"异常卷长 {name}")
            print(f"  {name}  {size / 1e6:,.1f} MB", flush=True)
            for attempt in range(7):
                f.seek(0, os.SEEK_END)
                offset = max(0, min(size, f.tell() - start))
                f.seek(start)
                h = hashlib.sha256()
                for b in read_fixed(f, offset):
                    h.update(b)
                try:
                    if offset < size:
                        last = time.monotonic()
                        for b in fetch_piece(name, url, local, offset, size):
                            h.update(b)
                            f.write(b)
                            if time.monotonic() - last > 10:
                                print(f"    {100 * (f.tell() - start) / size:.1f}%", flush=True)
                                last = time.monotonic()
                    if h.hexdigest() == part["sha256"]:
                        f.flush()
                        break
                    f.truncate(start)
                    raise ValueError(f"分卷校验失败 {name}")
                except (OSError, EOFError, ValueError, urllib.error.URLError) as exc:
                    if attempt == 6 or (local and isinstance(exc, OSError)):
                        raise
                    print(f"    {exc}，正在重试", flush=True)
                    time.sleep(min(2**attempt, 20))
            start += size
        ensure(start == total, "合卷长度异常")
        f.truncate(total)
        f.flush()
        os.fsync(f.fileno())
    verify_file(tmp, info)
    ensure(not dest.exists(), f"目标已存在 {dest.name}")
    os.replace(tmp, dest)


def unpack(info, args, cache, url):
    required = []
    for name, rec in info["contents"].items():
        p = inside(ROOT, name)
        if not existing(p, rec, args.verify):
            required.append((name, p, rec))
    if not required:
        return
    package = inside(cache, info["name"])
    transfer(info, package, cache, url, args.local)
    with zipfile.ZipFile(package) as z:
        ensure(len(z.namelist()) == len(info["contents"]) and
               set(z.namelist()) == set(info["contents"]), "压缩包与清单不符")
        for name, p, rec in required:
            zinfo = z.getinfo(name)
            ensure(zinfo.file_size == rec["size"], f"解压长度异常 {name}")
            with z.open(zinfo) as stream:
                commit_file(p, rec, read_fixed(stream, rec["size"]))
    if not args.keep:
        package.unlink()


def recover_shots(master, verify):
    cuts = json.loads((INFO / "镜头索引.json").read_text("utf-8"))
    print(f"还原或核对 {len(cuts)} 个独立镜头", flush=True)
    with master.open("rb") as src:
        def chunks(recipe):
            for step in recipe:
                if isinstance(step, str):
                    yield base64.b64decode(step, validate=True)
                else:
                    offset, size = step
                    ensure(offset >= 0 and 0 < size <= master.stat().st_size, "非法帧区间")
                    src.seek(offset)
                    yield from read_fixed(src, size)

        for name, item in cuts.items():
            p = inside(ROOT, name)
            if not existing(p, item, verify):
                commit_file(p, item, chunks(item["recipe"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", nargs="*", help="可填一项或多项，默认列出可选内容")
    parser.add_argument("--verify", action="store_true", help="只校验本地已有文件，不下载")
    parser.add_argument("--from-dir", dest="local", type=Path, help="离线使用已下载的原名分卷")
    parser.add_argument("--keep", action="store_true", help="保留通过校验的完整 ZIP")
    args = parser.parse_args()
    if args.local:
        args.local = args.local.resolve(strict=True)
    table = json.loads((INFO / "清单.json").read_text("utf-8"))
    repo = table["repo"]
    ensure(repo in ("guichao", "suihai") and table["tag"] == "v1.0.0", "发行标识不符")
    url = f"https://github.com/Chalmo8888/{repo}/releases/download/{table['tag']}/"
    groups, bundles = table["groups"], table["bundles"]
    if not args.selection or args.selection == ["list"]:
        print(f"《{table['title']}》可选组合")
        for name, desc in bundles.items():
            size = sum(groups[k]["size"] for k in desc["groups"] if k != "cuts")
            print(f"  {name:<12} {size / 1e9:6.2f} GB  {desc['label']}")
        print("可单独获取的内容")
        for name, entry in groups.items():
            print(f"  {name:<12} {entry['size'] / 1e9:6.2f} GB  {entry['label']}")
        return
    chosen = []
    for name in args.selection:
        if name in bundles:
            chosen += bundles[name]["groups"]
        elif name in groups:
            chosen.append(name)
        else:
            parser.error("未知选项 " + name)
    cache = inside(ROOT, ".release-cache")
    for k in dict.fromkeys(chosen):
        if k == "cuts":
            ensure("master" in chosen, "还原镜头前请获取母版")
            recover_shots(inside(ROOT, groups["master"]["path"]), args.verify)
            continue
        item = groups[k]
        print(item["label"], flush=True)
        if item["kind"] == "file":
            dest = inside(ROOT, item["path"])
            if not existing(dest, item, args.verify):
                transfer(item, dest, cache, url, args.local)
        else:
            ensure(item["kind"] == "zip", "未知文件类别")
            unpack(item, args, cache, url)
    print("所选文件均已通过 SHA-256 校验。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, EOFError, ValueError, zipfile.BadZipFile, urllib.error.URLError) as exc:
        sys.exit(f"未完成。{exc}")
