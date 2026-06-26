# 链动小铺 GPT 商品筛选工具

基于 Playwright 的链动小铺（pay.ldxp.cn）GPT/Team 商品自动筛选工具，用于查找 30 元以下、已上架、有库存的 GPT 或 Team 账号。

## 项目简介

本项目通过爬取链动小铺平台上已知的 GPT 相关店铺页面，自动筛选出符合以下条件的商品：

- 价格 ≤ 30 元
- GPT/Team 相关（包含 gpt、chatgpt、plus、team、openai、codex 等关键词）
- 已上架且有库存

## 环境要求

- Python 3.7+
- Playwright

## 安装步骤

```bash
# 1. 安装 Playwright
pip3 install playwright

# 2. 安装 Chromium 浏览器
python3 -m playwright install chromium
```

## 使用方法

### 主要脚本：ldxp_gpt_filter.py

这是推荐使用的脚本，**无需登录**，直接爬取公开店铺页面：

```bash
python3 ldxp_gpt_filter.py
```

**输出内容：**
- 有库存商品列表（价格、库存状态、质保情况、店铺、购买链接）
- 缺货商品列表

### 脚本运行流程

1. 遍历已知的 8 个 GPT 相关店铺
2. 解析每个店铺的商品页面
3. 筛选 30 元以下的 GPT/Team 商品
4. 区分有库存和缺货商品
5. 按价格排序输出结果

## 已知店铺列表

| 店铺ID | 说明 |
|--------|------|
| YXCTJAH4 | LDXP 专营店 |
| caitou | 菜头 Ai |
| Lucoo | Lucoo 店铺 |
| ZGD5QFB5 | 独享账号店 |
| shenqianAI | 深浅 AI |
| VR2QADTP | 会员自助充值小店 |
| plus7 | chatgpt plus 6 元 |
| ChatShare | ChatShare |

## 输出示例

```
============================================================
筛选结果
============================================================

✅ 有库存商品（3 个）：

1. OpenAI Codex 手机接码（质保1次成功接码）
   价格: ¥4.98
   库存: 库存充足
   质保: 有
   店铺: Lucoo
   链接: https://pay.ldxp.cn/shop/Lucoo

2. gpt接码，美国实卡（一般可绑3个号）
   价格: ¥5.5
   库存: 库存充足
   质保: 无
   店铺: Lucoo
   链接: https://pay.ldxp.cn/shop/Lucoo

❌ 缺货商品（5 个）：
...
```

## 其他脚本说明

| 脚本文件 | 功能 | 是否需要登录 |
|----------|------|-------------|
| ldxp_gpt_filter.py | GPT 商品筛选（推荐） | 否 |
| ldxp_search_with_cookie.py | 支持 Cookie 复用的搜索 | 首次需要 |
| ldxp_gpt_search_combined.py | 组合条件筛选 | 是 |
| ldxp_gpt_warranty_search.py | 质保商品筛选 | 是 |
| ldxp_check_item_status.py | 商品状态检查 | 是 |
| ldxp_captcha_manual.py | 手动验证码登录 | 是 |

## 添加新店铺

如需添加新的店铺，在 `ldxp_gpt_filter.py` 中修改 `SHOPS` 列表：

```python
SHOPS = [
    'YXCTJAH4',
    'caitou',
    'Lucoo',
    # 添加新店铺 ID
    'new_shop_id',
]
```

## 注意事项

1. **价格准确性**：脚本通过解析页面文本获取价格，部分商品价格可能因页面结构变化而不准确
2. **库存状态**：库存状态基于页面显示的"缺货/库存一般/库存少量/库存充足"判断
3. **商品类型**：筛选结果可能包含接码服务、API 额度等非直接 GPT 账号商品，需人工判断
4. **页面变化**：链动小铺页面结构可能更新，如脚本失效需调整解析逻辑

## 常见问题

### Q: 为什么没有找到某些店铺的商品？
A: 可能原因：
- 店铺页面结构变化
- 店铺已关闭或迁移
- 商品关键词不匹配

### Q: 价格显示为 0 元是怎么回事？
A: 这是解析错误，通常是由于页面文本中价格与商品名称未正确关联导致

### Q: 如何获取更多店铺？
A: 可以通过以下方式发现新店铺：
- 在链动小铺官网搜索 GPT 关键词
- 查看比价网站 recch.com
- 搜索引擎搜索"链动小铺 GPT 店铺"

## 项目结构

```
ldxp/
├── ldxp_gpt_filter.py          # 主要筛选脚本（推荐）
├── ldxp_search_with_cookie.py   # Cookie 复用搜索
├── ldxp_gpt_search_combined.py  # 组合条件筛选
├── ldxp_gpt_warranty_search.py  # 质保商品筛选
├── ldxp_check_item_status.py    # 商品状态检查
├── README.md                    # 本文件
├── README_状态筛选.md           # 状态筛选功能说明
├── 实现总结.md                  # 技术实现总结
└── 完成报告.md                  # 功能完成报告
```

## 更新日志

- 2026-06-25：优化解析逻辑，修复价格关联错误
- 2026-06-22：添加新店铺，更新筛选逻辑
- 2026-06-16：新增 GPT 搜索组合脚本
- 2026-06-09：添加状态筛选功能
- 2026-06-05：项目初始化
