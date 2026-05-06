"""Feishu Webhook Handler - 处理飞书消息触发信号"""

import os
import json
import logging
from typing import Dict, Optional
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeishuHookHandler:
    """飞书 Webhook 处理器"""

    def __init__(self, config_path: str = "/home/agent/vnpy_quant_feishu/config.json"):
        self.config_path = config_path
        self.webhook_url = None
        self.config = self._load_config()
        
        logger.info("FeishuHookHandler 初始化完成")

    def _load_config(self) -> Dict:
        """加载配置"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {
            "webhook_url": "",
            "api_token": "",  # VN.PY API token
            "enabled": True
        }

    async def handle_webhook(self, webhook_id: str, data: Dict):
        """处理飞书 Webhook"""
        try:
            message_type = data.get("type")
            
            if message_type == "trade_signal":
                await self.handle_trade_signal(data)
            elif message_type == "query_portfolio":
                await self.handle_query_portfolio(data)
            elif message_type == "risk_alert":
                await self.handle_risk_alert(data)
            else:
                logger.warning(f"未知消息类型：{message_type}")
                
        except Exception as e:
            logger.error(f"Webhook 处理失败：{e}")
            raise

    async def handle_trade_signal(self, data: Dict):
        """处理交易信号"""
        try:
            signal = {
                "symbol": data.get("symbol", ""),
                "direction": data.get("direction", ""),
                "volume": float(data.get("volume", 0)),
                "price": float(data.get("price", 0)),
                "strategy": data.get("strategy", "default"),
                "timestamp": datetime.now().isoformat()
            }
            
            # 调用 VN.PY Connector
            from vn_py_connector import get_connector
            connector = get_connector()
            order = connector.send_order(
                symbol=signal["symbol"],
                direction=signal["direction"],
                volume=signal["volume"],
                price=signal["price"]
            )
            
            response = {
                "status": "success",
                "message": f"订单已执行：{order.orderid}",
                "data": order.dict() if hasattr(order, 'dict') else str(order)
            }
            
            # 回传响应到飞书 Webhook
            await self.webhook_response(webhook_id, response)
            logger.info(f"交易信号处理完成：{signal}")
            
        except Exception as e:
            error_msg = f"{str(e)}"
            logger.error(error_msg)
            await self.webhook_response(
                webhook_id, 
                {"status": "error", "message": error_msg}
            )

    async def handle_query_portfolio(self, data: Dict):
        """处理持仓查询请求"""
        try:
            from vn_py_connector import get_connector
            connector = get_connector()
            positions = connector.get_positions()
            
            response = {
                "status": "success",
                "data": [
                    {
                        "symbol": p.symbol,
                        "direction": p.direction,
                        "volume": p.volume,
                        "frozen": p.frozen,
                        "price": p.price
                    } for p in positions
                ]
            }
            
            await self.webhook_response(data.get("webhook_id"), response)
            logger.info("持仓查询完成")
            
        except Exception as e:
            error_msg = f"{str(e)}"
            logger.error(error_msg)
            await self.webhook_response(
                data.get("webhook_id", ""),
                {"status": "error", "message": error_msg}
            )

    async def handle_risk_alert(self, data: Dict):
        """处理风险预警"""
        try:
            alert_type = data.get("alert_type", "")
            severity = data.get("severity", "medium")
            
            response = {
                "status": "success",
                "message": f"⚠️ 风险预警：{alert_type} (严重度：{severity})",
                "alert_data": data
            }
            
            await self.webhook_response(data.get("webhook_id"), response)
            logger.warning(f"风险预警已通知：{alert_type}")
            
        except Exception as e:
            error_msg = f"{str(e)}"
            logger.error(error_msg)

    async def webhook_response(self, webhook_id: str, data: Dict):
        """发送 Webhook 响应"""
        try:
            from vn_py_connector import get_connector
            connector = get_connector()
            
            # VN.PY + Feishu Webhook 集成逻辑
            await connector.webhook_response(webhook_id, data)
            
        except Exception as e:
            logger.error(f"Webhook 响应发送失败：{e}")


# 全局 Hook 处理器实例
handler = None

def get_handler() -> FeishuHookHandler:
    """获取全局处理器"""
    global handler
    if handler is None:
        handler = FeishuHookHandler()
    return handler
