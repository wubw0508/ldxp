# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品搜索脚本 (智能版)")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080}
        )
        page = context.new_page()
        
        # 1. 打开登录页面
        print("\n[步骤1] 打开登录页面...")
        try:
            page.goto('https://pay.ldxp.cn/merchant/login', timeout=60000)
            page.wait_for_load_state('networkidle', timeout=60000)
            time.sleep(10)  # 增加等待时间
        except Exception as e:
            print("打开页面失败: {}".format(str(e)))
            browser.close()
            return
        
        # 获取页面内容
        page_content = page.content()
        print("页面加载完成")
        print("页面内容长度: {}".format(len(page_content)))
        print("页面内容预览:")
        print(page_content[:500])
        
        # 查找所有 input 元素
        inputs = page.locator('input').all()
        print("找到 {} 个输入框".format(len(inputs)))
        for i, inp in enumerate(inputs):
            try:
                placeholder = inp.get_attribute('placeholder') or ''
                input_type = inp.get_attribute('type') or ''
                print("  Input {}: type={}, placeholder={}".format(i, input_type, placeholder))
            except:
                pass
        
        # 查找所有 button 元素
        buttons = page.locator('button').all()
        print("找到 {} 个按钮".format(len(buttons)))
        for i, btn in enumerate(buttons):
            try:
                text = btn.inner_text().strip()
                print("  Button {}: {}".format(i, text))
            except:
                pass
        
        # 尝试输入账号密码
        print("\n尝试输入账号密码...")
        try:
            # 查找用户名输入框
            for inp in inputs:
                try:
                    placeholder = inp.get_attribute('placeholder') or ''
                    if '用户名' in placeholder or '账号' in placeholder:
                        inp.fill('yoyowu')
                        print("已输入用户名")
                        break
                except:
                    pass
            
            # 查找密码输入框
            for inp in inputs:
                try:
                    input_type = inp.get_attribute('type') or ''
                    placeholder = inp.get_attribute('placeholder') or ''
                    if input_type == 'password' or '密码' in placeholder:
                        inp.fill('wubowen187')
                        print("已输入密码")
                        break
                except:
                    pass
        except Exception as e:
            print("输入账号密码时出错: {}".format(str(e)))
        
        # 尝试点击登录按钮
        print("\n尝试点击登录按钮...")
        try:
            # 查找登录按钮
            for btn in buttons:
                try:
                    text = btn.inner_text().strip()
                    if '登录' in text or '立即' in text:
                        print("找到按钮: {}".format(text))
                        btn.click()
                        print("已点击按钮")
                        time.sleep(3)
                        break
                except Exception as e:
                    print("点击按钮时出错: {}".format(str(e)))
                    continue
        except Exception as e:
            print("查找按钮时出错: {}".format(str(e)))
        
        # 检查登录状态
        current_url = page.url
        print("\n当前 URL: {}".format(current_url))
        
        if 'login' in current_url:
            print("登录失败（可能需要验证码）")
            print("请手动登录后，脚本将继续执行后续任务")
        else:
            print("登录成功！")
        
        # 2. 访问货源广场页面
        print("\n[步骤2] 访问货源广场页面...")
        try:
            page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square', timeout=60000)
            page.wait_for_load_state('networkidle', timeout=60000)
            time.sleep(3)
        except Exception as e:
            print("访问货源广场失败: {}".format(str(e)))
            browser.close()
            return
        
        # 3. 搜索"GPT"
        print("\n[步骤3] 搜索'GPT'...")
        try:
            # 查找搜索框
            search_inputs = page.locator('input').all()
            search_input = None
            
            for inp in search_inputs:
                try:
                    placeholder = inp.get_attribute('placeholder') or ''
                    if '商品' in placeholder or '搜索' in placeholder or '关键词' in placeholder:
                        search_input = inp
                        print("找到搜索框: {}".format(placeholder))
                        break
                except:
                    pass
            
            if search_input:
                search_input.fill('GPT')
                search_input.press('Enter')
                time.sleep(3)
                print("搜索完成")
            else:
                print("未找到搜索框")
        except Exception as e:
            print("搜索时出错: {}".format(str(e)))
        
        # 4. 获取搜索结果
        print("\n[步骤4] 获取搜索结果...")
        try:
            # 获取所有商品链接
            items = page.locator('a[href*="/item/"]').all()
            print("找到 {} 个商品链接".format(len(items)))
            
            # 输出商品信息
            print("\n商品列表：")
            print("-" * 60)
            for i, item in enumerate(items[:20]):  # 只显示前 20 个
                try:
                    text = item.inner_text().strip()
                    href = item.get_attribute('href')
                    print("{}. {}".format(i+1, text[:80]))
                    print("   链接: {}".format(href))
                except:
                    continue
        except Exception as e:
            print("获取商品列表时出错: {}".format(str(e)))
        
        # 截图
        page.screenshot(path='/tmp/opencode/ldxp_gpt_search.png', full_page=True)
        print("\n搜索结果截图已保存到: /tmp/opencode/ldxp_gpt_search.png")
        
        print("\n" + "=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()
