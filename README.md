# 🚀 VN.PY + Feishu 量化交易策略系统集成方案

## 📋 目录

- [系统架构](#系统架构)
- [安装步骤](#安装步骤)
- [配置指南](#配置指南)
- [使用说明](#使用说明)
- [示例策略](#示例策略)
- [故障排查](#故障排查)

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────┐
│                  Feishu Webhook                    │
│              (飞书消息触发事件)                      │
└────────────────┬────────────────────────────────────┘
                 │
        ┌────────┴────────┐
        │  VNConnect      │
        │ (交易连接器)      │
        └────────┬────────┘
                  │
     ┌────────────┴────────────┐
     │                         │
┌─────▼──────┐         ┌──────▼────────┐
│ 订单管理   │          │ 持仓监控      │
└────────────┘         └──────┬─────────┘
                              │
        ┌─────────────────────┴───────────┐
        │                                 │
┌───────▼─────────┐          ┌───────────▼─────────┐
│ CTA 策略         │          │ 风险预警            │
│ (趋势交易)       │          │ (风控监控)           │
└─────────────────┘          └─────────────────────┘
```

---

## 📦 安装步骤

### Step 1: VN.PY 安装（已完成✅）

```bash
cd /home/agent/vnpy_quant
python3 -m venv venv
source venv/bin/activate
pip install vnpy
```

验证安装：

```bash
python3 -c "import vnpy; print(vnpy.__version__)"  # 应输出版本号
```

### Step 2: 复制集成项目到本地

```bash
cp -r /home/agent/vnpy_quant_feishu ~/vnpy_quant_feishu
cd ~/vnpy_quant_feishu
chmod +x start.sh
```

### Step 3: 配置 Feishu Webhook URL

编辑 `config.json`：

```json
{
  "webhook_url": "https://open.feishu.cn/open-apis/v1/webhook/xxx",
  "api_token": "your_vnpy_api_token",
  "enabled": true,
  "vnpy_server": {
    "connect_url": "http://127.0.0.1:8888",
    "broker_id": "U8"
  }
}
```

### Step 4: 启动系统

**方式一：使用启动脚本**

```bash
cd ~/vnpy_quant_feishu
./start.sh
```

**方式二：直接运行主程序**

```bash
cd ~/vnpy_quant_feishu
source venv/bin/activate
python3 main.py
```

---

## ⚙️ 配置指南

### config.json 配置项说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `webhook_url` | string | 飞书 Webhook 地址（必需） |
| `api_token` | string | VN.PY API Token |
| `enabled` | boolean | 是否启用系统 |
| `vnpy_server.connect_url` | string | VN.PY 服务器地址 |
| `risk_manager.max_position` | int | 最大持仓量 |

### 添加策略配置

在 `strategies/` 目录下创建 JSON 文件：

```json
{
  "name": "my_strategy",
  "type": "CTA",
  "version": "1.0",
  "enabled": true,
  "parameters": {
    "symbol": "rb2405",
    "fast_period": 5,
    "slow_period": 20,
    "max_volume": 10
  }
}
```

---

## 📖 使用说明

### 基础操作

#### 发送交易信号到飞书

在飞书群机器人中发送：

```json
{
  "type": "trade_signal",
  "symbol": "rb2405",
  "direction": "long",
  "volume": 10,
  "price": 4050.5
}
```

系统响应示例：

```json
{
  "status": "success",
  "order_id": "order_20260506_001"
}
```

#### 查询持仓状态

发送：

```json
{
  "type": "query_portfolio"
}
```

响应示例：

```json
{
  "status": "success",
  "data": [
    {
      "symbol": "rb2405",
      "direction": "long",
      "volume": 10,
      "frozen": 0,
      "price": 4050.5
    }
  ]
}
```

---

## 📊 示例策略

### 1. 简单双均线策略 (`simple_moving_average.json`)

**交易逻辑:**
- 快线上穿慢线 → 做多
- 快线下穿慢线 → 做空
- 止盈：+10%
- 止损：-5%

**使用方法:**
1. 将配置放在 `~/vnpy_quant_feishu/strategies/`
2. 确保 `enabled: true`
3. 系统自动加载

---

## 🔧 故障排查

### 问题 1: VN.PY 连接失败

**现象:** `VNConnect.connect()` 返回错误

**解决方案:**

```bash
# 检查 VN.PY 服务器是否运行
cd /home/agent/vnpy_quant
source venv/bin/activate
python3 -c "import vnpy; print('VN.PY 版本:', vnpy.__version__)"

# 检查连接配置
cat ~/vnpy_quant_feishu/config.json | grep connect_url
```

### 问题 2: Webhook URL 无效

**现象:** 飞书机器人无响应

**解决方案:**

1. 确保 Webhook URL 已添加到群机器人权限中
2. 运行测试脚本验证：

```bash
cd ~/vnpy_quant_feishu
python3 test_webhook.py
```

### 问题 3: 策略不触发

**现象:** 发送交易信号后无反应

**检查清单:**

- ✅ 策略 `enabled: true`
- ✅ 配置中 `vnpy_server.connect_url` 正确
- ✅ API Token 已设置
- ✅ Webhook URL 权限正常

---

## 📈 性能监控

### 查看日志

```bash
tail -f ~/vnpy_quant_feishu/logs/main.log
```

### 系统状态检查

```bash
# 检查进程
ps aux | grep vnpy

# 检查端口占用 (8888)
netstat -tlnp | grep 8888
```

---

## 🛡️ 安全提示

1. **API Token 保密**：不要将 `api_token` 泄露到公共仓库
2. **Webhook URL 权限**：限制机器人只能接收特定类型消息
3. **风险参数配置**：确保 `max_position`、`stop_loss` 等风控参数合理

---

## 📚 相关资源

- [VN.PY 官方文档](https://www.vnpy.com/docs/)
- [飞书开放平台](https://open.feishu.cn)
- [上期所 API 文档](http://www.cffex.com.cn/cffexsite/portal/Home/api/)

---

## 📄 许可证

MIT License - See LICENSE file for details.

---

**版本:** v1.0.0  
**创建时间:** 2026-05-06  
**维护者:** @浩哥  

---

> 💡 **提示：** 如需更多策略示例或高级功能，请访问 [VN.PY 官方策略库](https://www.vnpy.com/docs/api/trading-strategies/)
