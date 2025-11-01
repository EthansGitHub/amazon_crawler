import time
from urllib.parse import quote_plus
from config import AMAZON_URL, MAX_PRODUCTS, DEBUG_MODE


class AmazonSearch:
    
    def __init__(self, page):
        self.page = page
        
    def search_products(self, keyword):
        print(f"\n正在搜索: {keyword}")
        
        search_url = f"{AMAZON_URL}/s?k={quote_plus(keyword)}"
        self.page.goto(search_url, wait_until='domcontentloaded', timeout=90000)
        
        try:
            try:
                popup_selectors = ["input[name='glowDoneButton']", "input#sp-cc-accept", "button[name='accept']"]
                for selector in popup_selectors:
                    try:
                        self.page.locator(selector).first.click(timeout=2000)
                        break
                    except Exception:
                        continue
            except Exception:
                pass
            
            self.page.wait_for_selector("div.s-main-slot [data-component-type='s-search-result']", timeout=90000)
            
            products = self._extract_product_links()
            
            if len(products) == 0:
                print("  ⚠️  未找到任何产品，可能的原因：")
                print("     - 页面结构变化")
                print("     - 搜索关键词无结果")
                print("     - 需要验证码或其他验证")
                print("  提示: 检查当前页面 URL:")
                print(f"     {self.page.url}")
                
                if DEBUG_MODE:
                    try:
                        screenshot_path = f"debug_search_{keyword.replace(' ', '_')}.png"
                        self.page.screenshot(path=screenshot_path, full_page=True)
                        print(f"  📸 已保存调试截图: {screenshot_path}")
                    except Exception as e:
                        print(f"  ✗ 保存截图失败: {e}")
            else:
                print(f"✓ 找到 {len(products)} 个产品")
            
            return products
            
        except Exception as e:
            print(f"✗ 搜索失败: {e}")
            print(f"  当前 URL: {self.page.url}")
            return []
            
    def _extract_product_links(self):
        products = []
        
        try:
            for _ in range(4):
                self.page.mouse.wheel(0, 1500)
                time.sleep(1.0)
            
            selectors = [
                "div[data-asin]:not([data-asin=''])",
                "div.s-result-item[data-asin]",
                "[data-component-type='s-search-result'][data-asin]",
                "div.s-main-slot [data-component-type='s-search-result']",
            ]
            
            product_elements = []
            
            for selector in selectors:
                product_elements = self.page.query_selector_all(selector)
                if len(product_elements) > 0:
                    break
            
            if len(product_elements) == 0:
                print(f"  ✗ 所有选择器都未找到产品")
                return products
            
            urls_seen = []
            scan_count = len(product_elements)
            
            for i in range(scan_count):
                try:
                    element = product_elements[i]
                    
                    asin = element.get_attribute("data-asin")
                    if not asin or not asin.strip():
                        continue
                    
                    asin = asin.strip()
                    
                    if len(asin) != 10:
                        continue
                    
                    clean_link = f"https://www.amazon.com/dp/{asin}"
                    
                    if clean_link in urls_seen:
                        continue
                    
                    urls_seen.append(clean_link)
                    
                    title = "Unknown Product"
                    try:
                        title_selectors = [
                            "a[data-type='productTitle']",
                            "[data-type='productTitle']",
                            "a.a-size-base.a-link-normal span",
                            "a.a-size-base span",
                            "h2 a span.a-text-normal",
                            "h2.a-size-mini span",
                            ".s-line-clamp-2",
                            "h2 a.a-link-normal",
                            "h2 span.a-size-base-plus",
                            "h2 span.a-size-medium",
                            "h2 span"
                        ]
                        
                        for t_selector in title_selectors:
                            title_element = element.query_selector(t_selector)
                            if title_element:
                                title = title_element.inner_text().strip()
                                if title:
                                    break
                    except Exception:
                        pass
                    
                    products.append({
                        "title": title,
                        "link": clean_link,
                        "asin": asin
                    })
                    
                    print(f"  #{len(products)} -> {title[:60]}...")
                    
                    if len(products) >= MAX_PRODUCTS:
                        break
                        
                except Exception:
                    continue
            
            if not products:
                print("  ⚠️  未找到有效产品，尝试换关键词或检查页面")
                    
        except Exception as e:
            print(f"✗ 提取产品链接失败: {e}")
            import traceback
            traceback.print_exc()
            
        return products
