# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def check_item_status(page, url):
    """检查商品状态"""
    try:
        page.goto(url, timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)
        time.sleep(2)
        
        content = page.content()
        
        # 使用精确检查方法：检查是否有购买按钮和价格
        has_buy_button = False
        has_price = False
        
        # 检查购买按钮
        buy_button_selectors = [
            'button:has-text("立即购买")',
            'button:has-text("购买")',
            'button:has-text("加入购物车")'
        ]
        
        for selector in buy_button_selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible():
                    has_buy_button = True
                    break
            except:
                pass
        
        # 检查价格
        price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
        for pattern in price_patterns:
            matches = re.findall(pattern, content)
            if matches:
                has_price = True
                break
        
        # 返回状态
        if has_buy_button and has_price:
            return '正常', '有购买按钮和价格'
        elif has_buy_button and not has_price:
            return '异常', '有购买按钮但无价格'
        elif not has_buy_button and has_price:
            return '异常', '有价格但无购买按钮'
        else:
            return '异常', '无购买按钮和价格'
    except Exception as e:
        return '错误', str(e)

def main():
    print("=" * 60)
    print("链动小铺链接状态检查脚本")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 登录
        print("\n[步骤1] 登录...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        print("✓ 已自动输入账号和密码")
        
        # 尝试自动点击登录按钮
        try:
            login_btn = page.locator('button:has-text("立即登录")').first
            login_btn.click()
            print("✓ 已自动点击登录按钮")
        except:
            print("⚠ 无法自动点击登录按钮，请手动点击")
        
        print("")
        print("=" * 60)
        print("请在浏览器中手动完成登录")
        print("等待 120 秒让用户完成登录操作...")
        print("=" * 60)
        
        # 等待用户手动登录
        time.sleep(120)
        
        # 检查登录状态
        current_url = page.url
        print("当前 URL: {}".format(current_url))
        if 'login' in current_url:
            print("⚠ 警告：可能未登录成功，尝试继续...")
        else:
            print("✓ 登录成功！")
        
        # 2. 访问货源广场
        print("\n[步骤2] 访问货源广场...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 3. 搜索"GPT"
        print("\n[步骤3] 搜索'GPT'...")
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        search_input.fill('GPT')
        search_input.press('Enter')
        time.sleep(3)
        
        # 4. 获取所有商品
        print("\n[步骤4] 获取商品...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品".format(len(items)))
        
        # 5. 检查每个商品的状态
        print("\n[步骤5] 检查商品状态...")
        print("-" * 60)
        
        valid_items = []
        invalid_items = []
        unknown_items = []
        
        for i, item in enumerate(items):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                
                print("检查商品 {}: {}".format(i+1, text[:50]))
                
                status, reason = check_item_status(page, href)
                
                if status == '正常':
                    valid_items.append({
                        'name': text[:80],
                        'url': href,
                        'status': status,
                        'reason': reason
                    })
                    print("  ✓ 状态正常")
                elif status == '异常':
                    invalid_items.append({
                        'name': text[:80],
                        'url': href,
                        'status': status,
                        'reason': reason
                    })
                    print("  ✗ 状态异常: {}".format(reason))
                else:
                    unknown_items.append({
                        'name': text[:80],
                        'url': href,
                        'status': status,
                        'reason': reason
                    })
                    print("  ? 状态未知")
                
            except Exception as e:
                print("  ✗ 检查失败: {}".format(str(e)))
                continue
        
        # 6. 输出结果
        print("\n" + "=" * 60)
        print("状态检查结果")
        print("=" * 60)
        
        print("\n状态正常且已上架的商品 ({} 个):".format(len(valid_items)))
        for i, item in enumerate(valid_items):
            print("{}. {}".format(i+1, item['name']))
            print("   链接: {}".format(item['url']))
            print()
        
        print("\n状态异常的商品 ({} 个):".format(len(invalid_items)))
        for i, item in enumerate(invalid_items):
            print("{}. {}".format(i+1, item['name']))
            print("   原因: {}".format(item['reason']))
            print("   链接: {}".format(item['url']))
            print()
        
        print("\n状态未知的商品 ({} 个):".format(len(unknown_items)))
        for i, item in enumerate(unknown_items):
            print("{}. {}".format(i+1, item['name']))
            print("   链接: {}".format(item['url']))
            print()
        
        print("=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()