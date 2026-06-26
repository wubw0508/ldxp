# AGENTS.md - ldxp 链动小铺项目

## 默认搜索方式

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
