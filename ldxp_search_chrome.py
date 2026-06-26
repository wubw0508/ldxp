# -*- coding: utf-8 -*-
"""
链动小铺 GPT 商品搜索脚本（使用Chrome配置文件）
"""
from playwright.sync_api import sync_playwright
import time
import re

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品搜索脚本（使用Chrome配置文件）")
    print("筛选条件: GPT/Team相关 且 价格<=30元 且 已上架有库存")
    print("=" * 60)
    
    with sync_playwright() as p:
        # 使用Chrome配置文件
        context = p.chromium.launch_persistent_context(
            user_data_dir='/home/ut000168@uos/.config/google-chrome/Default',
            headless=False
        )
        page = context.new_page()
        
        # 访问货源广场
        print("\n[步骤1] 访问货源广场...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square', timeout=60000)
        page.wait_for_load_state('networkidle', timeout=60000)
        time.sleep(3)
        
        # 检查是否需要登录
        if 'login' in page.url:
            print("⚠ 需要登录，请在浏览器中手动完成登录")
            print("等待登录中（最多3分钟）...")
            
            max_wait = 180
            start_time = time.time()
            
            while time.time() - start_time < max_wait:
                current_url = page.url
                if 'login' not in current_url:
                    print("✓ 登录成功！")
                    break
                time.sleep(2)
            else:
                print("⚠ 登录超时")
                context.close()
                return
        
        print("✓ 已登录，继续搜索...")
        
        # 搜索GPT
        print("\n[步骤2] 搜索'GPT'...")
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        if search_input and search_input.is_visible():
            search_input.fill('GPT')
            search_input.press('Enter')
            time.sleep(3)
            print("✓ 搜索完成")
        else:
            print("⚠ 未找到搜索框")
        
        # 获取商品列表
        print("\n[步骤3] 获取商品列表...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品链接".format(len(items)))
        
        # 筛选商品
        print("\n[步骤4] 筛选商品（价格<=30元 且 已上架）...")
        print("-" * 60)
        
        warranty_keywords = ['质保', '保修', '保障', '售后']
        qualified_items = []
        
        for i, item in enumerate(items):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                
                if not href or '/item/' not in href:
                    continue
                
                has_warranty = any(keyword in text for keyword in warranty_keywords)
                
                try:
                    page.goto(href, timeout=20000)
                    page.wait_for_load_state('networkidle', timeout=20000)
                    time.sleep(1)
                except:
                    continue
                
                content = page.content()
                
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
                
                price = None
                price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
                for pattern in price_patterns:
                    matches = re.findall(pattern, content)
                    if matches:
                        price = float(matches[0])
                        break
                
                if not has_buy_button or price is None:
                    print("✗ 跳过（状态异常）: {}".format(text[:50]))
                    continue
                
                if price <= 30:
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
        
        # 输出结果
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
        
        context.close()

if __name__ == '__main__':
    main()
