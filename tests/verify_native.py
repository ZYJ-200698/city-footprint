# -*- coding: utf-8 -*-
"""原生桥接 Mock 测试（Playwright 无头）

在页面脚本前注入 window.Capacitor 模拟件，覆盖：
隐私同意门、返回键优先级、原生分享、原生定位、原生备份、Service Worker 策略。
用法：先起本地服务 `python -m http.server 8770 --directory dist --bind 127.0.0.1`，再运行。
"""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8770/"
results = []

MOCK_TEMPLATE = """
(() => {
  const calls = { exitApp: 0, hideSplash: 0, style: 0, geo: 0, geoOpts: null, writes: [], shares: [], backListeners: [] };
  window.__nativeCalls = calls;
  window.Capacitor = {
    isNativePlatform: () => true,
    getPlatform: () => '__PLATFORM__',
    Plugins: {
      App: {
        addListener: (name, cb) => { calls.backListeners.push({ name, cb }); return Promise.resolve({ remove: () => {} }); },
        exitApp: () => { calls.exitApp += 1; },
      },
      Filesystem: {
        writeFile: async (opts) => { calls.writes.push(opts); return { uri: 'file:///mock-cache/' + opts.path }; },
      },
      Share: {
        share: async (opts) => { calls.shares.push(opts); },
      },
      Geolocation: {
        getCurrentPosition: async (opts) => {
          calls.geo += 1; calls.geoOpts = opts;
          return { coords: { longitude: 104.3371, latitude: 23.6126, accuracy: 5 } };
        },
      },
      SplashScreen: { hide: async () => { calls.hideSplash += 1; } },
      StatusBar: { setStyle: async () => { calls.style += 1; } },
    },
  };
})();
"""


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def open_page(pw, platform=None, preset_consent=False):
    browser = pw.chromium.launch()
    ctx = browser.new_context(
        viewport={"width": 390, "height": 844},
        is_mobile=True, has_touch=True,
        permissions=["geolocation"],
    )
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    if platform:
        page.add_init_script(MOCK_TEMPLATE.replace("__PLATFORM__", platform))
    if preset_consent:
        page.add_init_script("localStorage.setItem('fp_privacy_accepted_v1', '2026-01-01T00:00:00.000Z');")
    return browser, page, errors


def wait_booted(page):
    page.wait_for_selector("#nearby-fab", state="visible", timeout=20000)


def calls(page, expr):
    return page.evaluate(f"() => window.__nativeCalls.{expr}")


def main():
    with sync_playwright() as pw:
        # 1. Web 环境降级：无 Capacitor 时一切安全
        browser, page, errors = open_page(pw)
        page.goto(BASE, wait_until="load")
        wait_booted(page)
        info = page.evaluate("() => ({ native: window.NativeApp.isNative, platform: window.NativeApp.platform, cls: document.documentElement.className })")
        check("Web 降级 isNative=false", info["native"] is False)
        check("Web 降级 platform=web", info["platform"] == "web")
        check("Web 无 native-app class", "native-app" not in info["cls"])
        check("Web 不显示隐私门", page.locator("#privacy-gate").is_hidden())
        check("Web 无 JS 报错", not errors, "; ".join(errors[:2]))
        browser.close()

        # 2. Android 首启隐私门
        browser, page, errors = open_page(pw, platform="android")
        page.goto(BASE, wait_until="load")
        page.wait_for_selector("#privacy-gate", state="visible", timeout=10000)
        check("安卓首启显示隐私门", page.locator("#privacy-gate").is_visible())
        check("安卓 platform-android class", page.evaluate("() => document.documentElement.classList.contains('platform-android')"))
        check("隐私门出现时隐藏启动屏", page.evaluate("() => document.querySelector('#splash').classList.contains('hidden')"))
        check("StatusBar 设置被调用", calls(page, "style") >= 1)

        # 3. 不同意并退出
        page.click("#privacy-disagree")
        page.wait_for_timeout(300)
        check("不同意 -> exitApp", calls(page, "exitApp") == 1)
        check("不同意不写入同意标记", page.evaluate("() => !localStorage.getItem('fp_privacy_accepted_v1')"))
        browser.close()

        # 4. 同意并继续
        browser, page, errors = open_page(pw, platform="android")
        page.goto(BASE, wait_until="load")
        page.wait_for_selector("#privacy-gate", state="visible", timeout=10000)
        page.click("#privacy-agree")
        page.wait_for_timeout(300)
        check("同意后隐藏隐私门", page.locator("#privacy-gate").is_hidden())
        check("同意写入本机标记", (page.evaluate("() => localStorage.getItem('fp_privacy_accepted_v1')") or "").startswith("2026"))
        wait_booted(page)
        check("同意后继续启动", page.locator("#nearby-fab").is_visible())
        check("启动完成隐藏启动屏", calls(page, "hideSplash") >= 1)
        check("安卓不注册 Service Worker", page.evaluate(
            "() => (navigator.serviceWorker.getRegistrations ? navigator.serviceWorker.getRegistrations() : Promise.resolve([])).then(r => r.length)") == 0)

        # 5. 返回键转发与优先级
        reg = calls(page, "backListeners")
        check("注册 backButton 监听", len(reg) == 1 and reg[0]["name"] == "backButton")
        got = page.evaluate("""() => {
          window.__gotBack = false;
          window.addEventListener('native-back', () => { window.__gotBack = true; });
          window.__nativeCalls.backListeners[0].cb();
          return window.__gotBack;
        }""")
        check("backButton 转发 native-back 事件", got)

        page.evaluate("() => { document.querySelector('#photo-viewer').classList.remove('hidden'); document.querySelector('#sheet').classList.remove('hidden'); }")
        page.evaluate("() => window.dispatchEvent(new CustomEvent('native-back'))")
        page.wait_for_timeout(400)
        states = page.evaluate("() => ({ pv: document.querySelector('#photo-viewer').classList.contains('hidden'), sh: !document.querySelector('#sheet').classList.contains('hidden') })")
        check("返回键先关照片查看器", states["pv"])
        check("返回键不同时关记录弹层", states["sh"])
        page.evaluate("() => window.dispatchEvent(new CustomEvent('native-back'))")
        page.wait_for_function("() => document.querySelector('#sheet').classList.contains('hidden')", timeout=4000)
        check("返回键再关记录弹层", True)

        page.click("#nearby-fab")
        page.wait_for_selector("#nearby-sheet", state="visible", timeout=10000)
        page.evaluate("() => window.dispatchEvent(new CustomEvent('native-back'))")
        page.wait_for_function("() => document.querySelector('#nearby-sheet').classList.contains('hidden')", timeout=5000)
        check("返回键关闭周边发现", True)

        before = calls(page, "exitApp")
        page.evaluate("() => window.dispatchEvent(new CustomEvent('native-back'))")
        page.wait_for_timeout(300)
        check("空闲返回键退出应用", calls(page, "exitApp") == before + 1)

        # 6. 原生分享（统计页分享按钮）
        page.evaluate("() => window.switchTab('stats')")
        page.wait_for_selector("#btn-share", state="visible", timeout=5000)
        page.click("#btn-share")
        page.wait_for_function("() => window.__nativeCalls.shares.length > 0", timeout=15000)
        share = calls(page, "shares")[0]
        write = calls(page, "writes")[0]
        check("原生分享走系统分享面板", share.get("title") == "我的城市足迹")
        check("分享图写入缓存目录", write.get("directory") == "CACHE" and write.get("path", "").endswith(".png"))
        check("分享无 JS 报错", not errors, "; ".join(errors[:2]))

        # 7. 原生定位
        page.evaluate("() => window.switchTab('map')")
        page.click("#nearby-fab")
        page.wait_for_selector("#nearby-sheet", state="visible", timeout=10000)
        page.click("#nearby-geo")
        page.wait_for_function("() => window.__nativeCalls.geo > 0", timeout=10000)
        page.wait_for_function("() => document.querySelectorAll('#nearby-list .nr-row').length > 0", timeout=20000)
        rows = page.locator("#nearby-list .nr-row").count()
        check("原生定位查询周边成功", rows >= 1, f"{rows} 条")
        check("定位参数高精度", calls(page, "geoOpts.enableHighAccuracy") is True)
        browser.close()

        # 8. 原生备份导出
        browser, page, errors = open_page(pw, platform="android", preset_consent=True)
        page.goto(BASE, wait_until="load")
        wait_booted(page)
        page.evaluate("() => window.switchTab('me')")
        page.wait_for_selector("#btn-export", state="visible", timeout=5000)
        page.click("#btn-export")
        page.wait_for_function("() => window.__nativeCalls.shares.length > 0", timeout=15000)
        share = calls(page, "shares")[0]
        write = calls(page, "writes")[0]
        check("原生备份走系统分享面板", share.get("title") == "城市足迹备份")
        check("备份文件名正确", "城市足迹备份" in write.get("path", "") and write.get("path", "").endswith(".json"))
        check("备份无 JS 报错", not errors, "; ".join(errors[:2]))

        # 9. iOS 不弹安卓隐私门
        browser.close()
        browser, page, errors = open_page(pw, platform="ios")
        page.goto(BASE, wait_until="load")
        wait_booted(page)
        check("iOS 不弹安卓隐私门", page.locator("#privacy-gate").is_hidden())
        check("iOS platform-ios class", page.evaluate("() => document.documentElement.classList.contains('platform-ios')"))
        check("iOS 无 JS 报错", not errors, "; ".join(errors[:2]))
        browser.close()

    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)} / {len(results)} 通过")
    if failed:
        print("失败：", failed)
        sys.exit(1)


if __name__ == "__main__":
    main()
