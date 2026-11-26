# AGENTS.md - ldxp 链动小铺项目

## ⚡ 快捷命令：「开始」

当用户输入 **"开始"** 时，直接执行以下搜索流程（无需额外确认）：

```bash
python3 ldxp_scan.py 200
```

### 搜索要求（固化在 `ldxp_scan.py` 中）

- **搜索范围**：全网（PriceAI + 16688 + 魔卡Store + 闲鱼 + 拼多多 + DuckDuckGo + Bing + 百度 + 搜狗 + 微店 + 转转 + 淘宝 + 发卡平台 + 论坛社区）
- **价格上限**：200 元
- **商品类型**：plus、codex plus、gpt plus、team 账号
- **必须满足**：已上架、有库存、给出购买链接
- **不登录链动小铺**：不通过链动小铺账号扫描其官网数据（但 PriceAI 聚合中出现的 ldxp 链接可以输出）
- **自动过滤排除**：仅反代、已接码、半价资格、未接码、日抛、CPA格式、CapCut 等类型
- **结果导出**：`/tmp/ldxp_scan_result.json`

### 脚本位置

`ldxp_scan.py`（项目根目录）— 封装 `ldxp_web_search.py` + `ldxp_global_search.py`，自动过滤和排序

---

## 默认搜索方式（链动小铺站内）

搜索 GPT Plus/Team 商品时，**默认使用 `ldxp_all_search.py`** 脚本，通过商家后台货源广场 API（`merchantApi/MyParent/searchGoodsList`）进行全站跨店搜索。

### 不要使用的方式

- ~~`ldxp_gpt_filter.py`~~：逐店铺遍历，覆盖面窄，只能搜索已知店铺列表
- ~~`ldxp_search.py` / `ldxp_check_item_status.py`~~：需要手动登录，效率低

### 运行命令

```bash
# 默认搜索 ≤20 元的 GPT Plus/Team 商品（已上架、有库存）
python3 ldxp_all_search.py 20

# 可传入价格上限参数
python3 ldxp_all_search.py 30
```

### 脚本原理

1. 使用 Playwright 自动登录商家后台（账号已内置）
2. 获取 cookie 后调用 `merchantApi/MyParent/searchGoodsList` 接口
3. 按多个关键词（gpt plus、chatgpt plus、gpt team 等）全站搜索
4. 翻页拉取所有结果，去重后按价格排序输出
5. 结果导出至 `/tmp/ldxp_plus_team_le{价格}.json`

### 脚本位置

`ldxp_all_search.py`（项目根目录）

## 全网搜索方式

当用户要求"全网搜索"时，使用 `ldxp_web_search.py` 脚本，搜索链动小铺以外的平台（PriceAI 比价、魔卡Store、闲鱼、拼多多、搜索引擎）。

### 运行命令

```bash
# 全网搜索（PriceAI + 魔卡Store + 闲鱼 + 拼多多 + 搜索引擎）
python3 ldxp_web_search.py 20

# 仅搜 PriceAI 比价平台
python3 ldxp_web_search.py 20 --priceai

# 仅搜魔卡Store
python3 ldxp_web_search.py 20 --moka

# 仅搜搜索引擎
python3 ldxp_web_search.py 20 --web

# 仅搜闲鱼
python3 ldxp_web_search.py 20 --xianyu

# 仅搜拼多多
python3 ldxp_web_search.py 20 --pdd
```

### 脚本原理

1. **PriceAI 比价平台**：通过 Playwright 访问 priceai.cc，聚合链动小铺公开 storefront 及其他卡密平台的有货商品
2. **魔卡Store**：通过 urllib 访问 shop.moka-ai.com 商品页面
3. **搜索引擎**：通过 Playwright 访问 DuckDuckGo HTML 接口搜索 GPT Plus/Team 购买渠道
4. **闲鱼**：通过 Playwright 访问 goofish.com 搜索页面
5. **拼多多**：通过 Playwright 访问 yangkeduo.com 搜索页面
6. 结果导出至 `/tmp/web_plus_team_le{价格}.json`

### 链动小铺 + 全网组合搜索

```bash
# 先搜链动小铺
python3 ldxp_all_search.py 20

# 再搜全网（PriceAI + 魔卡 + 闲鱼 + 拼多多 + DuckDuckGo）
python3 ldxp_web_search.py 20

# 扩展全网搜索（Bing + 百度 + 搜狗 + 微店 + 转转 + 淘宝 + 发卡平台 + 论坛）
python3 ldxp_global_search.py 20
```

### 脚本位置

`ldxp_web_search.py`（项目根目录）

## 扩展全网搜索方式

当用户要求"全网搜索更多平台"时，使用 `ldxp_global_search.py` 脚本，搜索链动小铺和 PriceAI 以外的平台：

### 运行命令

```bash
# 全部平台搜索
python3 ldxp_global_search.py 20

# 按类别搜索
python3 ldxp_global_search.py 20 --se       # 所有搜索引擎（Bing + 百度 + 搜狗）
python3 ldxp_global_search.py 20 --shop      # 所有电商平台（微店 + 转转 + 淘宝）
python3 ldxp_global_search.py 20 --card      # 所有发卡平台（卡卡森林 + catfk + 独角数卡）
python3 ldxp_global_search.py 20 --forum     # 所有论坛社区（V2EX + Hostloc + GitHub + 吾爱破解）

# 单个平台搜索
python3 ldxp_global_search.py 20 --bing
python3 ldxp_global_search.py 20 --baidu
python3 ldxp_global_search.py 20 --sogou
python3 ldxp_global_search.py 20 --weidian
python3 ldxp_global_search.py 20 --zhuanzhuan
python3 ldxp_global_search.py 20 --taobao
python3 ldxp_global_search.py 20 --kakaslf
python3 ldxp_global_search.py 20 --catfk
python3 ldxp_global_search.py 20 --dujiaoka
python3 ldxp_global_search.py 20 --v2ex
python3 ldxp_global_search.py 20 --hostloc
python3 ldxp_global_search.py 20 --github
python3 ldxp_global_search.py 20 --52pojie
```

### 脚本原理

1. **搜索引擎**：Bing、百度、搜狗 — Playwright 搜索 GPT Plus/Team 购买渠道
2. **电商平台**：微店、转转、淘宝 — Playwright 搜索商品
3. **发卡平台**：卡卡森林、catfk.com、独角数卡 — urllib 获取商品页面
4. **论坛社区**：V2EX API、Hostloc、GitHub API、吾爱破解 — 搜索帖子/仓库
5. 结果导出至 `/tmp/global_plus_team_le{价格}.json`

### 三合一完整搜索

```bash
# 1. 链动小铺全站
python3 ldxp_all_search.py 20

# 2. PriceAI + 魔卡 + 闲鱼 + 拼多多 + DuckDuckGo
python3 ldxp_web_search.py 20

# 3. Bing + 百度 + 搜狗 + 微店 + 转转 + 淘宝 + 发卡平台 + 论坛
python3 ldxp_global_search.py 20
```

### 脚本位置

`ldxp_global_search.py`（项目根目录）
