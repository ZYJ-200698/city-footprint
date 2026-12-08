"""线上地址冒烟测试：验证已发布站点在真实浏览器中可用（配合小红书提交流程）。

用法：python tests/verify_live.py [BASE_URL]
"""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "https://zyj-200698.github.io/city-footprint/"
HERE = os.path.dirname(os.path.abspath(__file__))
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": 390, "height": 844}, device_scale_factor=2,
            is_mobile=True, has_touch=True,
            permissions=["geolocation"],
            geolocation={"latitude": 23.6126, "longitude": 104.3371},
        )
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        page.goto(BASE, wait_until="load", timeout=60000)
        page.wait_for_selector("#splash", state="detached", timeout=30000)
        page.wait_for_timeout(800)

        check("站点可打开", page.locator("#map").is_visible(), page.title())
        check("版本为 v2.13", "v2.13" in page.content())

        page.click("#nearby-fab")
        page.wait_for_selector("#nearby-sheet", state="visible")
        page.wait_for_function(
            "() => /收录/.test(document.querySelector('#nearby-status')?.textContent || '')", timeout=40000
        )
        check("显示全国收录规模", "33" in page.locator("#nearby-status").inner_text(),
              page.locator("#nearby-status").inner_text())

        n = page.evaluate(
            """async () => {
              const [lng, lat] = window.__nr.wgs2gcj(104.3371, 23.6126);
              return await window.__nr.query(lng, lat, '砚山县城');
            }"""
        )
        check("砚山县城周边查询可用", n >= 10, f"{n} 个村")

        page.click("#nearby-radius button[data-km='50']")
        page.wait_for_timeout(900)
        n50 = page.evaluate("() => window.__nr.state.results.length")
        check("切 50km 结果增多", n50 > n, f"{n} → {n50}")

        page.screenshot(path=os.path.join(HERE, "live_v213.png"))
        page.click("#nearby-close")
        page.wait_for_timeout(400)
        page.screenshot(path=os.path.join(HERE, "live_map_v213.png"))

        check("无 JS 运行错误", not errors, "; ".join(errors[:2]))
        browser.close()

    passed = sum(1 for r in results if r)
    print(f"\n===== {passed}/{len(results)} 通过 =====")
    if passed != len(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
