# -*- coding: utf-8 -*-
"""
链动小铺 GPT 商品搜索脚本（简化版）
运行后会打开浏览器，手动登录后自动搜索
"""
from playwright.sync_api import sync_playwright
import time
import re

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品搜索脚本")
    print("筛选条件: GPT/Team相关 且 价格<=30元 且 已上架有库存")
    print("=" * 60)
    
    with sync_playwright() as p:
        # 使用非无头模式，方便手动登录
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        # 1. 登录
        print("\n[步骤1] 打开登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login', timeout=60000)
        page.wait_for_load_state('networkidle', timeout=60000)
        time.sleep(3)
        
        # 自动输入账号密码
        try:
            page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
            page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
            print("✓ 已自动输入账号和密码")
        except Exception as e:
            print("⚠ 输入账号密码失败: {}".format(str(e)))
        
        print("\n" + "=" * 60)
        print("请在浏览器中手动完成登录：")
        print("  1. 输入验证码")
        print("  2. 点击'立即登录'按钮")
        print("  3. 等待登录成功")
        print("=" * 60)
        
        # 等待登录成功
        print("\n等待登录中（最多3分钟）...")
        max_wait = 180
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            current_url = page.url
            if 'login' not in current_url:
                print("✓ 登录成功！")
                break
            time.sleep(2)
        else:
            print("⚠ 登录超时，请重新运行脚本")
            browser.close()
            return
        
        # 2. 访问货源广场
        print("\n[步骤2] 访问货源广场...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square', timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)
        time.sleep(3)
        
        # 3. 搜索GPT
        print("\n[步骤3] 搜索'GPT'...")
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        if search_input and search_input.is_visible():
            search_input.fill('GPT')
            search_input.press('Enter')
            time.sleep(3)
            print("✓ 搜索完成")
        else:
            print("⚠ 未找到搜索框")
        
        # 4. 获取商品列表
        print("\n[步骤4] 获取商品列表...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品链接".format(len(items)))
        
        # 5. 筛选商品
        print("\n[步骤5] 筛选商品（价格<=30元 且 已上架）...")
        print("-" * 60)
        
        warranty_keywords = ['质保', '保修', '保障', '售后']
        qualified_items = []
        
        for i, item in enumerate(items):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                
                if not href or '/item/' not in href:
                    continue
                
                # 检查是否有质保关键词
                has_warranty = any(keyword in text for keyword in warranty_keywords)
                
                # 访问商品页面获取详情
                try:
                    page.goto(href, timeout=20000)
                    page.wait_for_load_state('networkidle', timeout=20000)
                    time.sleep(1)
                except:
                    continue
                
                content = page.content()
                
                # 检查购买按钮
                has_buy_button = False
                buy_selectors = [
                    'button:has-text("立即购买")',
                    'button:has-text("购买")',
                    'button:has-text("加入购物车")'
                ]
                for selector in buy_selectors:
                    try:
                        if page.locator(selector).first.is_visible():
                            has_buy_button = True
                            break
                    except:
                        pass
                
                # 检查价格
                price = None
                price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
                for pattern in price_patterns:
                    matches = re.findall(pattern, content)
                    if matches:
                        price = float(matches[0])
                        break
                
                # 判断状态
                if not has_buy_button or price is None:
                    print("✗ 跳过（状态异常）: {}".format(text[:50]))
                    continue
                
                # 应用筛选条件：价格 <= 30元
                if price <= 30:
                    # 检查是否是GPT/Team相关
                    text_lower = text.lower()
                    is_gpt = any(kw in text_lower for kw in ['gpt', 'chatgpt', 'team', 'openai', 'ai账号'])
                    
                    if is_gpt:
                        qualified_items.append({
                            'name': text[:80],
                            'url': href,
                            'price': price,
                            'has_warranty': has_warranty
                        })
                        print("✓ ¥{:.2f} - {}".format(price, text[:60]))
                        print("  质保: {} | 链接: {}".format("有" if has_warranty else "无", href))
                
            except Exception as e:
                continue
        
        # 6. 输出结果
        print("\n" + "=" * 60)
        print("搜索结果")
        print("=" * 60)
        
        if qualified_items:
            qualified_items.sort(key=lambda x: x['price'])
            
            print("\n找到 {} 个符合条件的商品：\n".format(len(qualified_items)))
            
            for i, item in enumerate(qualified_items):
                print("{}. {}".format(i+1, item['name']))
                print("   价格: ¥{:.2f}".format(item['price']))
                print("   质保: {}".format("有" if item['has_warranty'] else "无"))
                print("   链接: {}".format(item['url']))
                print()
        else:
            print("\n未找到符合条件的商品")
        
        print("=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        # 保持浏览器打开
        print("\n浏览器将保持打开，您可以继续操作")
        print("按 Ctrl+C 关闭脚本...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            browser.close()

if __name__ == '__main__':
    main()
