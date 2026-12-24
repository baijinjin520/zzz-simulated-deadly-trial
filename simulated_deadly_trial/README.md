<div align="center">

<img src="assets/cover.webp" alt="拟真鏖战试炼：一条龙自动挑战插件" width="820">

# 拟真鏖战试炼

**《绝区零》一条龙第三方插件：选择玩法、自动战斗、结算后连续下一层。**

[![Release](https://img.shields.io/github/v/release/baijinjin520/zzz-simulated-deadly-trial?style=flat-square&label=release&color=orange)](https://github.com/baijinjin520/zzz-simulated-deadly-trial/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/baijinjin520/zzz-simulated-deadly-trial/total?style=flat-square&label=downloads)](https://github.com/baijinjin520/zzz-simulated-deadly-trial/releases)
[![License](https://img.shields.io/github/license/baijinjin520/zzz-simulated-deadly-trial?style=flat-square&label=license)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-OneDragon-FFB000?style=flat-square)

[立即下载](https://github.com/baijinjin520/zzz-simulated-deadly-trial/releases/latest/download/simulated_deadly_trial.zip) · [怎么安装](#-安装) · [怎么使用](#-使用) · [常见问题](#-常见问题)

</div>

---

这是一个给你电脑上的 [一条龙助手](https://github.com/OneDragon-Anything/ZenlessZoneZero-OneDragon) 用的插件。装好以后，它会从大世界打开快捷手册，进入“拟真鏖战试炼”，按你在插件设置里选好的玩法走完整套流程。**开始、停止和自动战斗都沿用一条龙原有的设置，不需要再加任何快捷键。**

## ✨ 功能

- 🎯 **两种玩法由你选**：拟真鏖战试炼 / 鏖战试炼：狂澜。
- 🧭 **自动找入口**：快捷手册 → 作战 → 对应玩法那一行 → 前往 → 确定。
- 🖱️ **看懂当前按钮**：右下角是“开始挑战”还是“继续挑战”，按实际画面点。
- 🤖 **自动战斗**：进入战斗后调用一条龙当前的自动战斗配置。
- 🔁 **自动下一层**：胜利结算出现“下一层”就点，继续下一场。
- 🛑 **会停也会收手**：失败不重播，停止时一定关闭自动战斗；看不懂的画面不乱点。

本插件会使用 OCR 解析游戏画面并模拟点击，插件市场的风险标签为 `automation`、`ocr`。

## 📦 安装

1. 打开一条龙，在 **插件管理 → 导入 ZIP** 里选择 [`simulated_deadly_trial.zip`](https://github.com/baijinjin520/zzz-simulated-deadly-trial/releases/latest/download/simulated_deadly_trial.zip)。
2. 到应用列表里找到 **拟真鏖战试炼**，打开设置，选择要挑战的玩法。
3. 回到大世界，单独启动它，或者把它加入你平时的一条龙队伍。

> 更新或导入以后，请把一条龙**完全关闭再重新打开**。游戏界面需要是简体中文，画布按一条龙 1920×1080 的基准。

## 🎮 使用

### 先选玩法

在“拟真鏖战试炼”的设置中只有一个下拉框：

| 选项 | 对应的玩法 |
| --- | --- |
| 拟真鏖战试炼 | 原有挑战 |
| 鏖战试炼：狂澜 | 另一套挑战 |

选完自动保存。自动战斗策略、开始停止按键不在这里设置，直接去一条龙原来设置它们的地方。

### 开始挑战和继续挑战

| 大厅右下角 | 进入选人页后 |
| --- | --- |
| **继续挑战** | 游戏已经带出上次队伍，插件自动点“开始战斗”。 |
| **开始挑战** | 空队伍，**角色必须由你自己选**。插件会停下来等你，选好后你点“开始战斗”，它再接手自动战斗。 |

<details>
<summary><b>点开看：开始挑战时，插件等待你选角色的画面</b></summary>

<br>

![开始挑战后的空队伍选人页](assets/readme/team-manual.webp)

插件看到这页不会代选角色，也不会乱点。你选好以后请点右下角“开始战斗”。

</details>

### 结算和失败

- 胜利出现“挑战结果”页，右下角有 **下一层** → 自动点击，继续下一场。
- 角色阵亡出现倒计时（撤退 / 重播 / 分析）→ 点 **撤退** 到失败结算后停下，不点“重播”重复消耗时间。
- 失败结算没有“下一层”，不会误点；超时或识别不到按钮会说明卡在哪一步。

## 📸 页面预览

| 快捷手册 → 作战 | 选择玩法 |
| :---: | :---: |
| ![快捷手册中的两个玩法卡片](assets/readme/handbook.webp) | ![两个玩法的入口](assets/readme/mode-select.webp) |
| **继续挑战的大厅** | **胜利结算的“下一层”** |
| ![继续挑战大厅](assets/readme/lobby-continue.webp) | ![胜利结算与下一层](assets/readme/victory-next.webp) |
| **继续挑战带出的已有队伍** | **自动接手后的战斗** |
| ![已有队伍可直接开始战斗](assets/readme/team-continue.webp) | 启动一条龙当前自动战斗配置，插件不另配角色或技能，也不新增按键。 |

## 🔁 它按什么顺序做事

```text
大世界 → 快捷手册-作战 → 拟真鏖战试炼分类 → 按设置点那一行“前往”
      → 点“确定/确认” → 如出现立牌再按设置选一次 → 玩法大厅
      → 开始挑战或继续挑战 → 必要时等你手动选人 → 自动战斗
      → 挑战结果：有“下一层”就点 → 大厅或下一场战斗 → 直到失败或你停止
```

每一步都先确认按钮在对应区域出现再点击；点击后等画面改变，避免在过场动画里连点。

## 🧪 验证情况

- 离线测试覆盖文字匹配、按钮优先级、手动编队保护、安装包身份、画面坐标范围和文档完整性等。
- 用真实游戏截图核对过：两个玩法名称、前往、开始/继续挑战、开始战斗、下一层、失败提示、失败倒计时。
- “开始挑战”的空队伍路径按截图做了模拟：插件会等待手动选人，不自动点击“开始战斗”。“狂澜”走同一套识别逻辑，仍欢迎在实际游戏中继续反馈。
- **尚未完成覆盖完整通关的实机回归。** 自动点击、OCR 和不同加载速度仍需在实际的一条龙环境中持续验证。

## ❓ 常见问题

<details>
<summary><b>为什么点“开始挑战”后插件不动了？</b></summary>

<br>

因为这时游戏开的是**空队伍选人页**，选角色要你来做。插件正在等待，选好点“开始战斗”它就会继续。大厅里点“继续挑战”不会这样等，因为队伍已经存在。

</details>

<details>
<summary><b>为什么它不自动点“重播”？</b></summary>

<br>

角色阵亡后的倒计时画面有“重播”，但用户需求是挑战并继续下一层，不是无限重试同一层。所以只点“撤退”到失败结算并停下，把是否重打交给你。

</details>

<details>
<summary><b>为什么我的开始/结束按键没有被插件改掉？</b></summary>

<br>

因为插件只用一条龙的正常应用入口，自动战斗也调用一条龙现有的配置，没有新增热键监听。

</details>

<details>
<summary><b>从哪里看更口语化的步骤？</b></summary>

[文字版使用说明](使用说明.txt) 按新手操作顺序写了一遍，不需要理解代码术语。

</details>

## 🛠 开发

```text
simulated_deadly_trial/            可安装的插件根目录
├── app.py                        导航、战斗、结算和下一层的流程
├── decisions.py                  OCR 文字判断，可离线测试
├── config.py / setting_interface.py
├── screen_info/                  插件自己的画面区域
└── assets/                       封面与 README 截图（已去掉账号编号）
tests/                             离线测试，不需要游戏
.github/workflows/                 GitHub 自动校验与 Release
```

开发和发布使用模板指定的 [官方插件工具](https://github.com/OneDragon-Anyone/plugin-tools)。在仓库根目录执行：

```powershell
python -m pip install pyyaml
python -m unittest discover -s tests -v
git clone --depth 1 --branch v1 https://github.com/OneDragon-Anyone/plugin-tools.git .plugin-tools
python .plugin-tools/scripts/validate_plugin.py --repo . --strict
python .plugin-tools/scripts/build_zip.py --repo . --out dist
python .plugin-tools/scripts/validate_plugin.py --zip dist/simulated_deadly_trial.zip
```

**只改插件文件，不要改一条龙本体。** 第三方插件放在 `plugins/<APP_ID>/`，所以一条龙能直接发现它。作者、主页等信息以包内的 `plugin.json` 为准，不再由发布工作流临时改写。

### 更新版本

1. 修改 `simulated_deadly_trial/plugin.json` 的 `version`，每次把 `versionCode` 加 1。
2. 通过离线测试、官方严格校验和 ZIP 校验后，提交并推送 `main`。
3. 推送与版本一致的新标签（例如 `v0.1.4`）。官方 `Release Plugin` 工作流会再校验、打包并发布 ZIP。不要移动已有标签，也不要手工覆盖已发布附件；需要修改时发布更高版本。

## ⚠️ 免责声明

- 本插件仅供学习交流和自动化体验，使用本工具产生的一切风险由使用者自行承担。
- 本插件使用 OCR 和自动点击；这些能力在插件市场的风险标签中会明确标出。
- 游戏自动化可能违反游戏运营规则；是否使用以及后果由你自行判断。
- 插件不改游戏文件，不绕过游戏限制，也不内置任何交易或代练功能。
- 截图只用于说明界面识别，公开的图片已遮住右下角账号编号。

## 📄 许可证

[MIT](https://github.com/baijinjin520/zzz-simulated-deadly-trial/blob/main/LICENSE) © 2026 simulated_deadly_trial contributors
