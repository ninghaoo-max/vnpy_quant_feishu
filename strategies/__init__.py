"""策略管理模块 - 支持回测/实盘策略加载"""

import os
import json
from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class StrategyConfig:
    """策略配置"""
    name: str
    type: str          # CTA/TAA/ALGO
    version: str
    file_path: str
    enabled: bool = True


@dataclass
class BacktestResult:
    """回测结果"""
    strategy_name: str
    start_date: str
    end_date: str
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float


class StrategyManager:
    """策略管理器"""

    def __init__(self, strategies_dir: str = "/home/agent/vnpy_quant_feishu/strategies"):
        self.strategies_dir = strategies_dir
        self.loaded_strategies: Dict[str, StrategyConfig] = {}
        
        logger.info("StrategyManager 初始化完成")

    def load_strategy(self, strategy_name: str) -> Optional[StrategyConfig]:
        """加载策略"""
        try:
            strategy_path = os.path.join(
                self.strategies_dir, 
                f"{strategy_name}.json"
            )
            
            if not os.path.exists(strategy_path):
                return None
            
            with open(strategy_path, 'r') as f:
                config_data = json.load(f)
            
            config = StrategyConfig(
                name=config_data.get("name", strategy_name),
                type=config_data.get("type", "CTA"),
                version=config_data.get("version", "1.0"),
                file_path=strategy_path,
                enabled=config_data.get("enabled", True)
            )
            
            self.loaded_strategies[strategy_name] = config
            logger.info(f"策略加载成功：{strategy_name}")
            return config
            
        except Exception as e:
            logger.error(f"策略加载失败：{e}")
            raise

    def list_strategies(self) -> List[Dict]:
        """列出所有可用策略"""
        strategies = []
        
        try:
            for filename in os.listdir(self.strategies_dir):
                if filename.endswith(".json"):
                    with open(os.path.join(self.strategies_dir, filename)) as f:
                        config_data = json.load(f)
                    
                    strategies.append({
                        "name": config_data.get("name", filename),
                        "type": config_data.get("type", "CTA"),
                        "version": config_data.get("version", "1.0"),
                        "enabled": config_data.get("enabled", True)
                    })
                    
        except Exception as e:
            logger.error(f"策略列表读取失败：{e}")
            
        return strategies

    def get_config(self, strategy_name: str) -> Optional[Dict]:
        """获取策略配置"""
        if strategy_name in self.loaded_strategies:
            config = self.loaded_strategies[strategy_name]
            with open(config.file_path, 'r') as f:
                return json.load(f)
        return None

    def add_strategy(self, name: str, config_path: str):
        """添加策略配置"""
        try:
            strategy_config = {
                "name": name,
                "type": "CTA",
                "version": "1.0",
                "file_path": str(config_path),
                "enabled": True,
                "parameters": {
                    "max_volume": 100,
                    "stop_loss": 0.05,
                    "take_profit": 0.10
                }
            }
            
            # 保存配置
            config_file = os.path.join(
                self.strategies_dir, 
                f"{name}.json"
            )
            with open(config_file, 'w') as f:
                json.dump(strategy_config, f, indent=2)
            
            logger.info(f"策略添加成功：{name}")
            
        except Exception as e:
            logger.error(f"策略添加失败：{e}")

    def get_backtest_results(self, strategy_name: str) -> Optional[BacktestResult]:
        """获取回测结果"""
        results_file = os.path.join(
            self.strategies_dir,
            f"{strategy_name}_backtest.json"
        )
        
        if not os.path.exists(results_file):
            return None
        
        with open(results_file, 'r') as f:
            data = json.load(f)
        
        return BacktestResult(
            strategy_name=data.get("name", ""),
            start_date=data.get("start_date", ""),
            end_date=data.get("end_date", ""),
            total_return=data.get("total_return", 0),
            sharpe_ratio=data.get("sharpe_ratio", 0),
            max_drawdown=data.get("max_drawdown", 0),
            win_rate=data.get("win_rate", 0)
        )


# 全局策略管理器实例
strategy_manager = None

def get_strategy_manager() -> StrategyManager:
    """获取全局策略管理器"""
    global strategy_manager
    if strategy_manager is None:
        strategy_manager = StrategyManager()
    return strategy_manager
