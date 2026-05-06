"""主程序入口 - VN.PY + Feishu 量化交易策略系统"""

import os
import sys
import asyncio
import json
from vn_py_connector import get_connector, VNConnect, TradingSignal
from feishu_hook.handler import get_handler, FeishuHookHandler
from strategies import get_strategy_manager, StrategyManager


def load_config():
    """加载配置文件"""
    config_path = "/home/agent/vnpy_quant_feishu/config.json"
    
    if not os.path.exists(config_path):
        print(f"❌ 配置不存在：{config_path}")
        sys.exit(1)
    
    with open(config_path, 'r') as f:
        return json.load(f)


async def main():
    """主函数"""
    print("=" * 60)
    print("🚀 VN.PY + Feishu 量化交易策略系统")
    print("=" * 60)
    
    # 加载配置
    config = load_config()
    
    # 初始化连接器
    connector = get_connector()
    await connector.connect()
    print("✅ VN.PY 连接器已启动")
    
    # 初始化策略管理器
    manager = get_strategy_manager()
    strategies = manager.list_strategies()
    print(f"📦 可用策略：{len(strategies)}")
    
    # 初始化 Webhook 处理器
    handler = get_handler()
    webhook_url = config.get("webhook_url", "")
    
    if webhook_url:
        print(f"✅ Feishu Webhook 已启用：{webhook_url}")
        
        # 测试 Webhook
        await handler.handle_webhook(
            webhook_id="test_001",
            data={
                "type": "ping",
                "message": "👋 VN.PY + Feishu 系统就绪!"
            }
        )
    
    print("=" * 60)
    print("🎯 系统运行中...")
    print("=" * 60)
    
    # 保持运行
    try:
        while True:
            await asyncio.sleep(10)
    except KeyboardInterrupt:
        print("\n\n⚠️  系统已停止")


if __name__ == "__main__":
    asyncio.run(main())
