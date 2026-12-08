# 城市足迹（city-footprint）

> English: [README.en.md](README.en.md) | Live Demo: [https://zyj-200698.github.io/city-footprint/](https://zyj-200698.github.io/city-footprint/)
> 把去过的每一座城市点亮在地图上，记下日期、次数、笔记和照片。
> 数据只存在你自己手机里，不上传任何服务器。

<p align="center">
  <img src="docs/screenshots/china-map.jpeg" width="32%" alt="中国足迹地图">
  <img src="docs/screenshots/world-map.jpeg" width="32%" alt="世界足迹地图">
  <img src="docs/screenshots/footprint-stats.jpeg" width="32%" alt="足迹统计">
</p>

<p align="center">
  <b>中国足迹</b> · 省份逐层钻取到城市　|　<b>世界足迹</b> · 按国家标记　|　<b>足迹统计</b> · 探索进度一目了然
</p>

## 这是什么

「城市足迹」是一个装在手机上的轻量 PWA（网页应用，可添加到主屏幕，像普通 App 一样使用，支持离线）。它只做一件事，并把它做好：**帮你把走过的地方变成一张会发光的地图**。

## 它能帮你做什么

- **地图点亮足迹**：在中国地图上点开省份、逐层钻取到城市，点一下「我去过这里」，这座城市就亮了；去过的城市越多，省份的颜色越饱满。世界地图则按国家标记你的足迹。
- **城市清单**：所有去过的城市按时间排列，支持搜索，随时补记、修改、删除。
- **足迹统计**：去过多少座城市、累计旅行多少次、中国探索进程（X/370 城市）、世界探索进程（X/111 国家）、年度足迹时间轴——用数字和进度条看清自己走过的路。
- **笔记与照片**：每座城市可以写一段笔记、存几张照片。照片压缩后存在本机，打开就能回看。
- **愿望清单**：还没去、但想去的地方，先用蓝色虚线描边记下来，它会在地图上静静等你。
- **足迹分享图**：一键生成「地图 + 统计」合成图片，发给朋友看看你的足迹版图。
- **周边发现**（新）：地图右下角「📍」进去，定位你自己、在地图上点任意一点、或输入村名开头（至少 2 字）搜索，就能看到周边 5/10/20/50 公里内的所有村落，按距离从近到远排列。数据细到村级——全国 33 个省级单位共 73.6 万条点位，村名搜索走两字前缀 + 哈希分桶索引（1024 桶），单次查询只加载一个桶，不依赖任何在线接口，全部离线可用。香港数据混合统计单元与选区，非完整村级地名名录。
- **备份与迁移**：导出 / 导入 JSON 备份，换手机、清浏览器都不怕丢。
- **离线可用**：安装后断网也能打开、查看、记录，有网时自动更新。

## 一点心意

地图上每亮起一座城，都是一段真实的抵达：一次出差路过的清晨、一场说走就走的旅行、一个生活过很多年的地方。这个 App 不联网、不要账号、不收集任何数据——你的足迹只属于你。愿它陪你把「去过」变成「记得」，也提醒你：世界很大，还有很多格子等着被点亮。

## 安装到手机

无需应用商店、无需开发者账号，打开部署链接后添加到主屏幕即可：

- **iPhone / iPad**：用 Safari 打开 → 点底部「分享」→「添加到主屏幕」
- **安卓**：用 Chrome 打开 → 点右上角「⋮」→「安装应用」或「添加到主屏幕」

## 数据来源

- 中国地图：高德 DataV GeoAtlas（含台湾省与南海诸岛）
- 世界地图：Natural Earth
- 村级点位：china-village-boundaries（CC0，原始权利不明），由 `tools/village/build_provinces.py` 提取加工

## 技术栈

- 纯静态前端：原生 HTML/CSS/JS + ECharts 5.6.0（本地打包，无 CDN 依赖）
- PWA：manifest + Service Worker（核心预缓存 + 省级地图运行时缓存），全离线可用
- 原生容器：Capacitor 8（iOS / Android），插件：App、Filesystem、Share、Geolocation、SplashScreen、StatusBar
- 数据边界：记录存 localStorage，照片存 IndexedDB，均为本机私有存储
- 构建工具：`tools/build_data.py`（数据加工）、`tools/village/build_provinces.py`（村级点位）、`tools/build_village_search.py`（村名搜索索引）、`tools/make_icons.py`（图标生成）

## 目录结构

```
workspace-013/city-footprint/
├── src/                    # 源码（本地预览/构建源）
│   ├── index.html / app.js / native.js / styles.css / sw.js / privacy.html
│   ├── lib/echarts.min.js
│   ├── icons/              # PWA 图标（含 maskable 自适应图标）
│   └── assets/
│       ├── geo/china.json / world.json / city/{adcode}.json
│       └── data/village/   # 村级点位分省 JSON + search/ 哈希桶索引
├── dist/                   # 构建产物（PWA 部署用，cap sync 的 webDir）
├── android/ · ios/         # Capacitor 原生工程
├── package.json · capacitor.config.json
├── tools/                  # 数据与图标构建脚本
├── tests/                  # 验收脚本与截图证据
└── docs/screenshots/       # 应用截图（本 README 使用）
```

## 本地开发

```bash
# 重新生成数据
python tools/build_data.py
python tools/village/build_provinces.py            # 村级点位（可 --only 指定省份）
python tools/build_village_search.py               # 数据变更后重建村名搜索索引
# 本地预览（src 目录起任意静态服务）
cd src && python -m http.server 8080
```

## 原生构建（Capacitor 8）

```bash
npm install
npm run sync:web          # src -> dist
npx cap sync              # dist -> android/ios 原生工程
npm run native:android    # 同步并打开 Android Studio
npm run native:ios        # 同步并打开 Xcode（需 macOS）
```

- Android：定位权限已写入 `AndroidManifest.xml`，国内渠道首启需隐私同意（已在应用内实现）；正式发布前请更换唯一包名（`capacitor.config.json` 的 `appId`）并配置签名。
- iOS：定位/相册/相机用途说明已写入 `Info.plist`；最终编译、签名与上架需 macOS + Xcode，隐私政策公开 URL 需提交至 App Store Connect。
- 验收脚本：`tests/verify25.py`（全量回归）、`tests/verify_search.py`（村名搜索）、`tests/verify_native.py`（原生桥接）、`tests/verify_village_pipeline.py`（数据管线），均需先在 `dist` 起 8770 端口本地服务（后者除外）。

## 开源协议

代码采用 [MIT License](LICENSE) 开源（`Copyright (c) 2026 ZYJ-200698`）；`assets/data/village/` 下的村级点位数据来自第三方开源整理（`china-village-boundaries`，CC0 声明但原始权利不明），按其上游条款使用，仅作个人旅行参考，不作权威地理或导航依据。

