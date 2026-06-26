# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync
import time
import re

def main():
    print("=" * 60)
    print("链动小铺 GPT/Team 账号搜索")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=['--no-sandbox', '--disable-setuid-sandbox', '--ignore-certificate-errors', '--proxy-server=direct://']
        )
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            ignore_https_errors=True,
            viewport={'width': 1280, 'height': 800}
        )
        page = context.new_page()
        stealth_sync(page)
        
        # 1. 打开登录页面
        print("\n[步骤1] 打开登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login', timeout=60000, wait_until='networkidle')
        time.sleep(3)
        
        # 2. 自动输入账号密码
        print("[步骤2] 自动输入账号密码...")
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        time.sleep(0.5)
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        time.sleep(0.5)
        
        # 截图
        page.screenshot(path='/tmp/opencode/login_ready.png')
        
        print("")
        print("=" * 60)
        print("✓ 已自动输入账号密码")
        print("")
        print("浏览器窗口已打开！请在浏览器中：")
        print("  1. 如有验证码请输入")
        print("  2. 点击「立即登录」按钮")
        print("")
        print("等待您登录中（最多120秒）...")
        print("=" * 60)
        
        # 3. 等待登录成功
        max_wait = 120
        start_time = time.time()
        logged_in = False
        
        while time.time() - start_time < max_wait:
            current_url = page.url
            if 'login' not in current_url:
                print("\n✓ 登录成功！")
                logged_in = True
                break
            time.sleep(2)
            elapsed = int(time.time() - start_time)
            if elapsed % 10 == 0:
                print("  等待中... {}秒".format(elapsed))
        
        if not logged_in:
            print("\n✗ 登录超时（{}秒）".format(max_wait))
            print("请确保在浏览器中点击了「立即登录」按钮")
            browser.close()
            return
        
        time.sleep(2)
        
        # 4. 访问货源广场
        print("\n[步骤4] 访问货源广场...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square', timeout=60000, wait_until='networkidle')
        time.sleep(3)
        
        # 5. 搜索GPT
        print("[步骤5] 搜索GPT商品...")
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        search_input.fill('GPT')
        search_input.press('Enter')
        time.sleep(5)
        
        # 6. 获取所有商品
        print("[步骤6] 获取商品列表...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品".format(len(items)))
        
        # 7. 筛选GPT/Team相关商品
        print("\n[步骤7] 筛选GPT/Team相关商品...")
        print("-" * 60)
        
        qualified_items = []
        
        for idx, item in enumerate(items):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                
                # 过滤掉教程、账号等非订阅商品
                exclude_keywords = ['教程', '账号', '成品号', '试用', '代开', '虚拟卡', '充值卡', '卡密', '子号']
                if any(keyword in text for keyword in exclude_keywords):
                    continue
                
                # 只保留GPT Plus/Team相关商品
                gpt_keywords = ['gpt', 'chatgpt', 'plus', 'team', '订阅']
                if not any(keyword in text.lower() for keyword in gpt_keywords):
                    continue
                
                # 访问商品详情页获取价格
                page.goto(href, timeout=30000, wait_until='networkidle')
                time.sleep(2)
                
                page_text = page.locator('body').inner_text()
                
                # 检查是否下架
                if '已下架' in page_text or '已售罄' in page_text or '库存不足' in page_text:
                    print("✗ [{}] 已下架/缺货: {}".format(idx+1, text[:40]))
                    continue
                
                # 获取价格
                price = None
                price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
                for pattern in price_patterns:
                    matches = re.findall(pattern, page_text)
                    if matches:
                        price = float(matches[0])
                        break
                
                if price is None:
                    print("✗ [{}] 未找到价格: {}".format(idx+1, text[:40]))
                    continue
                
                # 价格合理性检查
                if price < 1 or price > 500:
                    print("✗ [{}] 价格异常: ¥{:.2f} - {}".format(idx+1, price, text[:40]))
                    continue
                
                # 检查是否有质保
                if '无质保' in text:
                    has_warranty = False
                else:
                    warranty_keywords = ['质保', '保修', '保障', '售后']
                    has_warranty = any(keyword in text for keyword in warranty_keywords)
                
                qualified_items.append({
                    'name': text[:100],
                    'url': href,
                    'price': price,
                    'has_warranty': has_warranty
                })
                
                warranty_str = "有质保" if has_warranty else "无质保"
                print("✓ ¥{:.2f} [{}] {}".format(price, warranty_str, text[:50]))
                
            except Exception as e:
                continue
        
        # 8. 输出结果
        print("\n" + "=" * 60)
        print("搜索结果")
        print("=" * 60)
        
        if qualified_items:
            # 按价格排序
            qualified_items.sort(key=lambda x: x['price'])
            
            print("\n找到 {} 个符合条件的GPT/Team商品：\n".format(len(qualified_items)))
            
            for i, item in enumerate(qualified_items):
                warranty_status = "有质保" if item['has_warranty'] else "无质保"
                print("{}. {}".format(i+1, item['name']))
                print("   价格: ¥{:.2f} [{}]".format(item['price'], warranty_status))
                print("   链接: {}".format(item['url']))
                print()
            
            # 保存结果到文件
            with open('/tmp/opencode/gpt_results.txt', 'w') as f:
                f.write("GPT/Team账号搜索结果（按价格排序）\n")
                f.write("=" * 60 + "\n\n")
                for i, item in enumerate(qualified_items):
                    warranty_status = "有质保" if item['has_warranty'] else "无质保"
                    f.write("{}. {}\n".format(i+1, item['name']))
                    f.write("   价格: ¥{:.2f} [{}]\n".format(item['price'], warranty_status))
                    f.write("   链接: {}\n\n".format(item['url']))
            print("结果已保存到: /tmp/opencode/gpt_results.txt")
        else:
            print("\n未找到符合条件的商品")
        
        print("=" * 60)
        print("搜索完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()
