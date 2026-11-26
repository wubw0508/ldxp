# -*- coding: utf-8 -*-
"""
全网 GPT Plus/Team/Codex Plus 商品一键搜索（≤ 指定价格）

封装了以下完整搜索流程：
  1. ldxp_web_search.py    — PriceAI + 16688 + 魔卡Store + 闲鱼 + 拼多多 + DuckDuckGo
  2. ldxp_global_search.py — Bing + 百度 + 搜狗 + 微店 + 转转 + 淘宝 + 发卡平台 + 论坛

特点：
  - 不登录链动小铺、不扫描链动小铺官网（但 PriceAI 聚合的 ldxp 链接会保留）
  - 自动过滤掉「仅反代、已接码、半价资格、未接码、日抛、CPA格式、CapCut」等类型
  - 只保留已上架、有库存、价格 ≤ 上限的商品
  - 结果按价格升序输出并导出 JSON

用法:
  python3 ldxp_scan.py 200          # 搜索 ≤200 元的商品
  python3 ldxp_scan.py 20           # 搜索 ≤20 元的商品
  python3 ldxp_scan.py              # 默认 ≤200 元

触发关键词: 输入"开始"即运行本脚本（在 AGENTS.md 中配置）
"""
import json, os, re, sys, subprocess, tempfile

# ─── 配置 ───────────────────────────────────────────
DEFAULT_MAX_PRICE = 200

# 需要排除的商品类型关键词（正则，不区分大小写）
EXCLUDE_PATTERNS = [
    r'半价资格', r'半价名额', r'不是\s*成品',
    r'Free普号', r'free成品',
    r'仅反代', r'反代',
    r'已接马', r'已接码', r'已接吗', r'已接🐴',
    r'未接马', r'未接码', r'未接m', r'未接🐴', r'未接ma', r'未接玛',
    r'需要codex接', r'需要接码', r'需要接🐴', r'需接🐴',
    r'日抛',
    r'CPA格式',
    r'CapCut',
    # 试用资格号（非成品账号，需自己开通）
    r'试用资格', r'0元试用', r'试用team',
    # Office 365 等非 GPT 商品
    r'Office\s*365',
]

# 搜索脚本路径（相对于本文件所在目录）
SCRIPTS = [
    'ldxp_web_search.py',
    'ldxp_global_search.py',
]

# JSON 输出路径
OUTPUT_JSON = '/tmp/ldxp_scan_result.json'

# ─── 工具函数 ─────────────────────────────────────────
def should_exclude(name):
    """检查商品名称是否匹配排除规则"""
    for p in EXCLUDE_PATTERNS:
        if re.search(p, name, re.IGNORECASE):
            return True, p
    return False, None


def load_json(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def clean_link(url):
    """清理链接，去掉 utm 参数等跟踪信息（保留核心链接）"""
    if not url:
        return url
    # 去掉 utm_* 参数
    if '?' in url:
        base = url.split('?')[0]
        return base
    return url


def filter_results(items):
    """过滤并排序结果"""
    filtered = []
    excluded = []
    for it in items:
        name = it.get('name', '') or it.get('title', '') or ''
        price = it.get('price')
        stock = it.get('stock', 0)

        # 只保留有价格的
        if price is None:
            continue

        # 只保留有库存的
        if isinstance(stock, (int, float)) and stock <= 0:
            continue

        # 应用排除规则
        excl, pattern = should_exclude(name)
        if excl:
            excluded.append((it, pattern))
            continue

        filtered.append(it)

    # 按价格升序
    filtered.sort(key=lambda x: float(x.get('price', 9999)))
    return filtered, excluded


# ─── 主流程 ──────────────────────────────────────────
def main():
    max_price = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_MAX_PRICE

    project_dir = os.path.dirname(os.path.abspath(__file__))

    print("=" * 70)
    print(f"  全网 GPT Plus/Team/Codex Plus 一键搜索（≤ ¥{max_price}）")
    print(f"  不登录链动小铺 · 自动过滤反代/接码/半价资格等")
    print("=" * 70)
    print()

    all_results = []
    excluded_summary = []

    for script in SCRIPTS:
        script_path = os.path.join(project_dir, script)
        if not os.path.exists(script_path):
            print(f"  ⚠ 脚本不存在: {script}")
            continue

        print(f"  ▶ 运行 {script} {max_price} ...")

        try:
            proc = subprocess.run(
                ['python3', script_path, str(max_price)],
                capture_output=True, text=True, timeout=600,
                cwd=project_dir
            )
            # 脚本输出仅供参考，不影响结果
            if proc.returncode != 0 and proc.stderr:
                # 只打印前几行错误
                err_lines = proc.stderr.strip().split('\n')[:3]
                for line in err_lines:
                    print(f"    {line}")
        except subprocess.TimeoutExpired:
            print(f"    ⚠ 超时（600s），跳过")
        except Exception as e:
            print(f"    ⚠ 异常: {e}")

        # 读取脚本输出的 JSON
        if script == 'ldxp_web_search.py':
            json_path = f'/tmp/web_plus_team_le{max_price}.json'
        else:
            json_path = f'/tmp/global_plus_team_le{max_price}.json'

        items = load_json(json_path)
        if items:
            print(f"    读取 {len(items)} 条原始结果")

            # 对 global_search 的结果，只保留有价格且有库存的
            if script == 'ldxp_global_search.py':
                priced = [it for it in items
                          if it.get('price') is not None and it.get('stock', 0) and it.get('stock') != '未知']
                if priced:
                    items = priced

            all_results.extend(items)
        else:
            print(f"    无结果或 JSON 读取失败")
        print()

    # 去重（按链接）
    seen = set()
    deduped = []
    for it in all_results:
        link = it.get('link', '') or it.get('url', '')
        if link and link not in seen:
            seen.add(link)
            deduped.append(it)

    # 过滤
    filtered, excluded = filter_results(deduped)

    # 输出排除摘要
    if excluded:
        print(f"── 已排除 {len(excluded)} 个商品 ──")
        for it, p in excluded:
            name = (it.get('name', '') or it.get('title', ''))[:50]
            print(f"  [{p}] ¥{it.get('price', '?')} {name}")
        print()

    # 输出结果
    print("=" * 70)
    print(f"  ✅ 符合条件结果（{len(filtered)} 个）")
    print(f"  条件: ≤¥{max_price} · 已上架 · 有库存 · 非反代/接码/半价资格")
    print("=" * 70)
    print()

    if not filtered:
        print("  未找到符合条件的商品。")
    else:
        for i, it in enumerate(filtered, 1):
            price = it.get('price', '?')
            stock = it.get('stock', '?')
            platform = it.get('platform', '') or it.get('source', '')
            name = it.get('name', '') or it.get('title', '')
            link = it.get('link', '') or it.get('url', '')
            clean = clean_link(link)

            print(f"  {i}. ¥{price}  库存{stock}件  [{platform}]")
            print(f"     {name}")
            print(f"     链接: {clean}")
            print()

    # 导出 JSON
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(filtered, f, ensure_ascii=False, indent=2)
    print(f"  ✓ 已导出 {OUTPUT_JSON}")
    print("=" * 70)

    return filtered


if __name__ == '__main__':
    main()
