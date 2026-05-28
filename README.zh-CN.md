# Google Ads Agent Skill

一个公开、通用、可复用的 Codex Skill，用于 Google Ads 数据分析与安全优化流程。它通过 Google Ads API 拉取真实账户数据，帮助 Agent 审计广告系列、关键词、搜索词、转化追踪、设备和时段表现，并基于用户自己的产品信息生成优化建议。

[English README](README.md)

## 功能

- 拉取广告系列、关键词、搜索词表现
- 审计设备、时段、广告系列、质量得分
- 查看转化操作、转化拆分、网页转化标签代码
- 默认 dry-run 的安全写操作：
  - 添加关键词
  - 添加广告系列否定关键词
  - 暂停关键词
  - 设置移动端出价调整
  - 按用户提供的 JSON 替换广告排期
- 支持产品画像文件，让分析根据用户自己的产品、市场、人群、转化目标进行判断
- 不硬编码任何账户 ID、公司名、网站、人群偏好或地域策略

## 环境要求

- Python 3.9+
- Google Ads API 权限
- `google-ads.yaml` 配置文件，包含 developer token、OAuth client、refresh token，以及可选的 manager account login customer ID

安装依赖：

```bash
python3 -m pip install -r requirements.txt
```

## 配置

复制环境变量模板：

```bash
cp .env.example .env
```

设置变量：

```bash
export GOOGLE_ADS_CONFIG="/absolute/path/to/google-ads.yaml"
export GOOGLE_ADS_CUSTOMER_ID="YOUR_CUSTOMER_ID"
export GOOGLE_ADS_OUTPUT_DIR="./google-ads-output"
export GOOGLE_ADS_PRODUCT_PROFILE="./product_profile.example.json"
```

测试 API 连接：

```bash
python3 scripts/list_accounts.py
```

## 产品画像

这个 skill 不预设你的公司、网站、目标人群、投放国家、设备偏好或转化优先级。请用产品画像提供业务上下文：

```bash
cp product_profile.example.json product_profile.json
export GOOGLE_ADS_PRODUCT_PROFILE="./product_profile.json"
```

产品画像可以包含：

- 产品名和网站
- 核心价值主张
- 目标用户
- 投放市场
- 主要转化和次要转化
- 理想搜索意图
- 应排除的搜索意图
- 目标 CPA
- 漏斗、季节性、合规、落地页等备注

Agent 在判断搜索意图、识别垃圾词、排序优化建议时，应优先参考这个文件。

## 快速开始

拉取广告系列数据：

```bash
python3 scripts/fetch_campaigns.py --date_range LAST_30_DAYS --format table
```

拉取关键词数据：

```bash
python3 scripts/fetch_keywords.py --date_range LAST_30_DAYS --min_clicks 1 --format json
```

拉取搜索词：

```bash
python3 scripts/fetch_search_terms.py --date_range LAST_30_DAYS --min_clicks 1 --format json
```

审计设备和时段：

```bash
python3 scripts/audit_device_metrics.py --date_range LAST_30_DAYS
python3 scripts/audit_time_segments.py --date_range LAST_30_DAYS
```

检查转化追踪：

```bash
python3 scripts/list_conversion_actions.py
python3 scripts/check_conversions.py --date_range LAST_30_DAYS
```

## 安全写操作

所有会修改 Google Ads 的脚本默认都是 dry-run，只展示计划，不真正执行。只有加上 `--apply` 才会提交修改。

添加关键词：

```bash
python3 scripts/add_keywords.py --ad_group_id AD_GROUP_ID --match_type PHRASE "example keyword"
python3 scripts/add_keywords.py --ad_group_id AD_GROUP_ID --match_type PHRASE --apply "example keyword"
```

添加否定关键词：

```bash
python3 scripts/add_negative_keywords.py --campaign_id CAMPAIGN_ID --match_type BROAD "irrelevant query"
python3 scripts/add_negative_keywords.py --campaign_id CAMPAIGN_ID --match_type BROAD --apply "irrelevant query"
```

暂停关键词：

```bash
python3 scripts/pause_keyword.py --resource_name "customers/CUSTOMER_ID/adGroupCriteria/AD_GROUP_ID~CRITERION_ID"
python3 scripts/pause_keyword.py --resource_name "customers/CUSTOMER_ID/adGroupCriteria/AD_GROUP_ID~CRITERION_ID" --apply
```

## 脚本说明

| 脚本 | 用途 |
|---|---|
| `list_accounts.py` | 列出可访问的 Google Ads 账户 |
| `fetch_campaigns.py` | 拉取广告系列指标 |
| `fetch_keywords.py` | 拉取关键词指标 |
| `fetch_search_terms.py` | 拉取搜索词指标 |
| `audit_campaign_metrics.py` | 审计出价策略、花费、转化、展示份额 |
| `audit_device_metrics.py` | 按设备拆分表现 |
| `audit_time_segments.py` | 按小时和星期拆分表现 |
| `audit_quality_score.py` | 查看关键词质量得分组件 |
| `list_conversion_actions.py` | 列出转化操作和设置 |
| `check_conversions.py` | 查看广告系列/转化操作的转化拆分 |
| `get_conversion_settings.py` | 查看转化操作详细设置 |
| `get_conversion_labels.py` | 获取网页转化标签代码 |
| `list_custom_goals.py` | 列出自定义转化目标 |
| `backup_conversions.py` | 导出转化操作元数据 |
| `add_keywords.py` | dry-run 优先的关键词新增 |
| `add_negative_keywords.py` | dry-run 优先的否定关键词新增 |
| `pause_keyword.py` | dry-run 优先的关键词暂停 |
| `adjust_mobile_bids.py` | dry-run 优先的移动端出价调整 |
| `adjust_ad_schedules.py` | dry-run 优先的广告排期替换 |

## 公开仓库安全提醒

不要提交：

- `google-ads.yaml`
- OAuth client secret JSON
- refresh token
- 真实账户导出数据
- 包含商业机密的产品画像

仓库内置 `.gitignore` 已拦截常见敏感文件，但公开前仍应手动检查一次提交内容。

## License

MIT
