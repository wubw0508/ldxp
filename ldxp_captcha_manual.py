# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time
import re

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品筛选脚本")
    print("条件：价格 < 30元 且 有质保")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 打开登录页面
        print("\n[步骤1] 打开登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 自动输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        print("✓ 已自动输入账号和密码")
        print("")
        print("=" * 60)
        print("请在浏览器中手动完成以下操作：")
        print("  1. 输入验证码")
        print("  2. 点击'立即登录'按钮")
        print("=" * 60)
        
        # 等待登录成功
        print("\n等待登录中...")
        max_wait = 300
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            current_url = page.url
            print("当前 URL: {}".format(current_url))
            
            # 检测登录成功的多种标志
            if 'login' not in current_url:
                print("✓ 登录成功！(URL 变化)")
                break
            
            # 检查页面是否包含登录后的内容
            try:
                page_content = page.content()
                if '工作台' in page_content or '控制台' in page_content or 'dashboard' in page_content.lower():
                    print("✓ 登录成功！(页面内容变化)")
                    break
            except:
                pass
            
            time.sleep(2)
        else:
            print("✗ 登录超时")
            browser.close()
            return
        
        # 等待页面加载
        time.sleep(3)
        
        # 2. 访问货源广场
        print("\n[步骤2] 访问货源广场...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 3. 搜索"GPT"
        print("\n[步骤3] 搜索'GPT'...")
        search_input = page.locator('input[placeholder="请输入商品名称"]')
        search_input.fill('GPT')
        search_input.press('Enter')
        time.sleep(3)
        
        # 4. 获取所有商品
        print("\n[步骤4] 获取商品...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品".format(len(items)))
        
        # 5. 筛选符合条件的商品
        print("\n[步骤5] 筛选商品...")
        print("筛选条件：")
        print("  - 有质保：价格 < 30元")
        print("  - 无质保：价格 < 6元")
        print("-" * 60)
        
        qualified_items = []
        
        # 先获取所有商品的基本信息
        items_info = []
        for i, item in enumerate(items):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                items_info.append({'index': i, 'text': text, 'href': href})
            except:
                continue
        
        print("共 {} 个商品待分析".format(len(items_info)))
        
        # 逐个访问商品详情页获取价格
        for item_info in items_info:
            try:
                i = item_info['index']
                text = item_info['text']
                href = item_info['href']
                
                # 过滤掉教程、账号等非GPT模型或Team账号的商品
                exclude_keywords = ['教程', '账号', '成品号', '试用', '代开', '虚拟卡', '充值卡', '卡密', '子号']
                if any(keyword in text for keyword in exclude_keywords):
                    continue
                
                # 只保留GPT Plus/Team相关的商品
                gpt_keywords = ['gpt', 'chatgpt', 'plus', 'team', '订阅']
                if not any(keyword in text.lower() for keyword in gpt_keywords):
                    continue
                
                # 访问商品详情页
                page.goto(href, timeout=30000)
                page.wait_for_load_state('networkidle', timeout=30000)
                time.sleep(2)
                
                # 获取页面内容
                content = page.content()
                page_text = page.locator('body').inner_text()
                
                # 检查商品是否下架或没库存
                if '已下架' in page_text or '已售罄' in page_text or '库存不足' in page_text or '暂时缺货' in page_text:
                    print("✗ 已下架/缺货: {}".format(text[:50]))
                    continue
                
                # 获取价格 - 使用更精确的正则表达式
                # 查找主要价格显示区域
                price = None
                
                # 方法1: 查找商品详情页中的价格
                price_selectors = [
                    r'价格[：:]\s*[¥￥]?\s*(\d+\.?\d*)',
                    r'[¥￥]\s*(\d+\.?\d*)',
                    r'(\d+\.?\d*)\s*元'
                ]
                
                for pattern in price_selectors:
                    matches = re.findall(pattern, page_text)
                    if matches:
                        # 取第一个匹配的价格
                        price = float(matches[0])
                        break
                
                if price is None:
                    print("✗ 未找到价格: {}".format(text[:50]))
                    continue
                
                # 价格合理性检查 - GPT Plus/Team 价格通常在 100-300 元之间
                if price < 10 or price > 500:
                    print("✗ 价格异常: ¥{:.2f} - {}".format(price, text[:50]))
                    continue
                
                # 检查是否有质保 - 更精确的判断
                # 如果商品名称中明确写了"无质保"，则判定为无质保
                if '无质保' in text:
                    has_warranty = False
                else:
                    warranty_keywords = ['质保', '保修', '保障', '售后']
                    has_warranty = any(keyword in text for keyword in warranty_keywords)
                
                # 根据是否有质保，应用不同的价格限制
                if has_warranty and price < 30:
                    qualified_items.append({
                        'name': text[:80],
                        'url': href,
                        'price': price,
                        'has_warranty': True
                    })
                    print("✓ ¥{:.2f} [有质保] - {}".format(price, text[:60]))
                    print("  链接: {}".format(href))
                elif not has_warranty and price < 6:
                    qualified_items.append({
                        'name': text[:80],
                        'url': href,
                        'price': price,
                        'has_warranty': False
                    })
                    print("✓ ¥{:.2f} [无质保] - {}".format(price, text[:60]))
                    print("  链接: {}".format(href))
                
            except Exception as e:
                print("✗ 获取失败: {}".format(str(e)[:50]))
                continue
        
        # 返回搜索结果页面
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # 6. 输出结果
        print("\n" + "=" * 60)
        print("筛选结果")
        print("=" * 60)
        
        if qualified_items:
            qualified_items.sort(key=lambda x: x['price'])
            
            print("\n找到 {} 个符合条件的商品：\n".format(len(qualified_items)))
            
            for i, item in enumerate(qualified_items):
                warranty_status = "有质保" if item['has_warranty'] else "无质保"
                print("{}. {}".format(i+1, item['name']))
                print("   价格: ¥{:.2f} [{}]".format(item['price'], warranty_status))
                print("   链接: {}".format(item['url']))
                print()
        else:
            print("\n未找到符合条件的商品")
        
        print("=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        # 保持浏览器打开
        print("\n浏览器将保持打开，按 Ctrl+C 关闭...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            browser.close()

if __name__ == '__main__':
    main()
