import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8770/"
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, ".."))
results = []


def check(name, condition, detail=""):
    results.append((name, bool(condition)))
    print(f"{'PASS' if condition else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def main():
    search_dir = os.path.join(PROJECT, "src", "assets", "data", "village", "search")
    with open(os.path.join(search_dir, "index.json"), encoding="utf-8") as fh:
        index = json.load(fh)
    sizes = [os.path.getsize(os.path.join(search_dir, name)) for name in os.listdir(search_dir) if name.endswith(".json")]

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        errors = []
        responses = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda response: responses.append(response.url) if "/assets/data/village/" in response.url else None)
        page.goto(BASE, wait_until="load")
        page.wait_for_selector("#splash", state="detached", timeout=20000)
        page.click("#nearby-fab")
        page.wait_for_selector("#nearby-sheet", state="visible")

        page.evaluate("() => window.__nr.search('磨憨')")
        page.wait_for_selector("#nearby-list .nr-row", timeout=10000)
        hits = page.locator("#nearby-list .nr-row").count()
        loaded = page.evaluate("() => ({ provs: Object.keys(window.__nr.state.provs), buckets: Object.keys(window.__nr.state.searchBuckets) })")
        province_loads = [url for url in responses if url.rsplit("/", 1)[-1] not in ("index.json",) and "/search/" not in url]
        check("两字村名搜索返回结果", hits >= 1, f"{hits} 条")
        check("搜索不加载任何省级全量点位", not province_loads and not loaded["provs"], f"省文件={province_loads}")
        check("搜索只载入一个哈希桶", len(loaded["buckets"]) == 1, str(loaded))
        check("索引为1024桶且单桶小于3MB", index["buckets"] == 1024 and max(sizes) < 3 * 1024 * 1024, f"最大 {max(sizes) / 1024:.0f} KB")

        before = len(responses)
        page.evaluate("() => window.__nr.search('磨')")
        page.wait_for_timeout(200)
        check("单字输入不触发额外数据请求", len(responses) == before)
        check("单字输入显示明确提示", "至少输入" in page.locator("#nearby-status").inner_text())

        page.evaluate("() => Promise.all([window.__nr.search('磨憨'), window.__nr.search('北京')])")
        page.wait_for_timeout(200)
        race_status = page.locator("#nearby-status").inner_text()
        race_list = page.locator("#nearby-list").inner_text()
        check("并发搜索只保留最后一次结果", "北京" in race_status and "北京" in race_list, f"状态={race_status}；列表={race_list[:80]}")

        page.evaluate("() => window.__nr.search('磨憨')")
        page.wait_for_selector("#nearby-list .nr-row")
        page.context.set_offline(True)
        page.evaluate("() => window.__nr.search('磨憨')")
        page.wait_for_timeout(200)
        check("已载入搜索桶可离线复用", page.locator("#nearby-list .nr-row").count() >= 1)
        page.context.set_offline(False)

        page.locator("#nearby-list .nr-row").first.click()
        page.wait_for_timeout(1000)
        check("搜索结果可继续查询周边", "km 内共" in page.locator("#nearby-status").inner_text())
        check("无 JavaScript 运行错误", not errors, "; ".join(errors))
        browser.close()

    passed = sum(1 for _, ok in results if ok)
    print(f"\n===== {passed}/{len(results)} 通过 =====")
    if passed != len(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
