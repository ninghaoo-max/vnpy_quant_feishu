"""
飞书 Webhook 集成测试脚本

使用方式:
1. 修改 config.json 中的 webhook_url
2. 运行此脚本发送测试消息
3. 观察 VN.PY + Feishu 系统的响应
"""

import asyncio
import json


async def test_webhook(webhook_url: str, message: dict):
    """发送测试 Webhook 消息"""
    
    try:
        import urllib.request
        import ssl
        
        # 创建 SSL 上下文 (忽略证书验证)
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        # 发送 POST 请求
        data = json.dumps(message).encode('utf-8')
        req = urllib.request.Request(
            webhook_url,
            data=data,
            headers={
                'Content-Type': 'application/json'
            },
            method='POST'
        )
        
        with urllib.request.urlopen(req, context=ctx, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            
            print("=" * 60)
            print("📩 Webhook 响应:")
            print(json.dumps(result, indent=2))
            print("=" * 60)
            
            return result
            
    except Exception as e:
        print(f"❌ Webhook 发送失败：{e}")
        raise


def main():
    """主函数"""
    
    print("=" * 60)
    print("🧪 VN.PY + Feishu Webhook 测试脚本")
    print("=" * 60)
    
    # 加载配置
    config_path = "/home/agent/vnpy_quant_feishu/config.json"
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    webhook_url = config.get("webhook_url", "")
    
    if not webhook_url:
        print("\n⚠️  Webhook URL 未配置!")
        print("请在 config.json 中添加 webhook_url，然后运行:")
        print("    python3 test_webhook.py")
        return
    
    print(f"\n📍 Webhook URL: {webhook_url}")
    print("=" * 60)
    
    # 测试消息列表
    test_messages = [
        {
            "type": "ping",
            "message": "👋 VN.PY + Feishu 系统就绪!"
        },
        {
            "type": "trade_signal",
            "symbol": "rb2405",
            "direction": "long",
            "volume": 10,
            "price": 4050.5,
            "strategy": "simple_moving_average"
        },
        {
            "type": "query_portfolio"
        }
    ]
    
    # 发送测试消息
    for i, msg in enumerate(test_messages, 1):
        print(f"\n📦 发送测试消息 {i}...")
        asyncio.run(test_webhook(webhook_url, msg))
    
    print("\n✅ 所有测试完成!")


if __name__ == "__main__":
    main()
