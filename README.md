<div align="center">

<img src="custom_components/szgas/brand/icon.png" width="120" alt="logo"/>

# 🔥 苏州燃气 · Suzhou Gas

**Home Assistant 自定义集成 · 非官方**

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Made for HA](https://img.shields.io/badge/Home_Assistant-2024.4%2B-41BDF5.svg)](https://www.home-assistant.io/)

余额 · 用气量 · 表读数 · 阀门状态，每天自动同步

只需一个**客户号**——无需微信授权、无需 Cookie，长期免维护

</div>

---

## ✨ 功能

| 实体 | 说明 |
|:---|:---|
| 💰 **燃气余额** | 负数表示欠费，可用于缴费提醒自动化 |
| 🔢 **表读数** | 累计读数，一键接入 HA 能源面板 |
| 📊 **今日用量** | 当日用气量（m³），附昨日用量 |
| 🔧 **阀门状态** | 开阀 / 关阀 |

实体附带属性：户名、地址、表号、表类型、抄表日期、阶梯年累计与档位阈值。

支持**多户监控**：重复添加集成，每户输一个客户号。

## 📍 适用范围

苏州燃气集团用户（智能物联网表），供气覆盖：

**姑苏区 · 吴中区 · 相城区 · 高新区** 全境，**工业园区 · 吴江区 · 常熟市 · 太仓市** 部分区域

> 📌 客户号为纯数字，燃气缴费单可查。

## 📦 安装

### 方式一：HACS（推荐）

1. HACS → 右下角 **⋯ → 自定义仓库**
2. 填入 `https://github.com/Qliangw/szgas`，类别选 **Integration** → 添加
3. 搜索 **Suzhou Gas** → 下载 → 重启 Home Assistant

### 方式二：手动

<details>
<summary>点击展开</summary>

把 `custom_components/szgas/` 整个文件夹复制到 HA 配置目录的 `custom_components/` 下：

```
config/custom_components/szgas/
```

重启 Home Assistant。

</details>

## ⚙️ 配置

1. **设置 → 设备与服务 → 添加集成** → 搜索 **Suzhou Gas**
2. 输入**客户号**（纯数字，燃气缴费单上有；或在「苏州燃气」微信公众号 → 我的 里查看）
3. 完成 —— 设备「苏州燃气」及 4 个传感器就绪

数据每天凌晨上报一次，默认 24 小时自动刷新，可在集成配置项中调整（1 ~ 24 小时）。

## ⚡ 接入能源面板

**设置 → 仪表盘 → 能源 → 添加燃气个体资源 → 选择「表读数」→ 单位 m³**

之后 HA 自动按日统计用气量并折算费用。

## 🔄 手动刷新

- **服务**：调用 `szgas.refresh`，立即刷新全部账户（可绑定到仪表盘按钮）
- **单实体**：开发者工具 → 操作 → `homeassistant.update_entity`

## ❓ 常见问题

<details>
<summary><b>数据多久更新一次？</b></summary>

燃气表每天凌晨上报一次，白天看到的是昨日结算值；充值后余额次日生效。

</details>

<details>
<summary><b>读数和我家表上不一样？</b></summary>

显示的是表端最近一次上报值，请以表具机械读数为准。

</details>

<details>
<summary><b>会话 / Cookie 会过期吗？</b></summary>

不会。本集成只需客户号，无微信授权，长期免维护。

</details>

## ⚠️ 安全提醒

燃气公司接口无鉴权，知道客户号即可查询余额和住址，**请不要公开自己的客户号**。

## 📄 免责声明

- 本项目为**非官方**个人作品，与苏州燃气集团及其关联方无任何关系，未获其授权或认可。
- 通过解析其微信公众号网页接口获取数据，接口随时可能变更或失效，**不保证持续可用**，由此造成的数据缺失或中断不承担任何责任。
- 余额、用量、阶梯等信息**仅供参考**，一切以燃气公司账单和表具读数为准；请勿将本集成的数据作为缴费金额、用气安全（如阀门状态、欠费停气）的判断依据。
- 仅供个人学习和家庭自动化使用，禁止商用或批量抓取等滥用行为，使用者需自行遵守当地法律法规。
- 因使用本项目产生的任何直接或间接损失，作者不承担责任；若相关方认为本项目侵犯其权益，请联系删除。

---

<div align="center">

**[MIT](LICENSE)** © 2026 Qliangw

如果这个集成对你有用，欢迎 ⭐ Star

</div>
