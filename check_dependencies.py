"""依赖检查和系统验证脚本"""

import os
import sys


def check_vnpy():
    """检查 VN.PY 安装"""
    try:
        import vnpy
        print(f"✅ VN.PY 版本：{vnpy.__version__}")
        return True
    except ImportError:
        print("❌ VN.PY 未安装")
        return False


def check_feishu_config():
    """检查飞书配置"""
    config_path = "/home/agent/vnpy_quant_feishu/config.json"
    
    if not os.path.exists(config_path):
        print(f"⚠️  配置文件不存在：{config_path}")
        return False
    
    import json
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    webhook_url = config.get("webhook_url", "")
    if not webhook_url:
        print("⚠️  Webhook URL 未配置")
        return False
    
    print(f"✅ Webhook URL 已配置：{webhook_url[:50]}...")
    return True


def check_strategies():
    """检查策略配置"""
    strategies_dir = "/home/agent/vnpy_quant_feishu/strategies"
    
    if not os.path.exists(strategies_dir):
        print(f"⚠️  策略目录不存在：{strategies_dir}")
        return []
    
    strategies = []
    for filename in os.listdir(strategies_dir):
        if filename.endswith(".json"):
            with open(os.path.join(strategies_dir, filename)) as f:
                strategies.append(filename.replace(".json", ""))
    
    print(f"✅ 可用策略：{len(strategies)}")
    for s in strategies:
        print(f"   - {s}")
    
    return strategies


def check_logs():
    """检查日志目录"""
    log_dir = "/home/agent/vnpy_quant_feishu/logs"
    
    if os.path.exists(log_dir):
        print(f"✅ 日志目录已创建：{log_dir}")
    else:
        print(f"⚠️  日志目录不存在，正在创建...")
        os.makedirs(log_dir)


def main():
    """主函数"""
    
    print("=" * 60)
    print("🔍 VN.PY + Feishu 系统 - 依赖检查")
    print("=" * 60)
    
    checks = [
        ("VN.PY 安装", check_vnpy),
        ("飞书配置", check_feishu_config),
        ("策略加载", check_strategies),
        ("日志目录", check_logs)
    ]
    
    all_passed = True
    
    for name, check_func in checks:
        print(f"\n{name}:")
        try:
            result = check_func()
            if result is False:
                all_passed = False
        except Exception as e:
            print(f"❌ 检查失败：{e}")
            all_passed = False
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("✅ 所有检查通过！系统可以运行")
        print("\n启动命令:")
        print("  cd /home/agent/vnpy_quant_feishu")
        print("  ./start.sh")
    else:
        print("⚠️  部分检查未通过，请修复后再启动")
    
    print("=" * 60)


if __name__ == "__main__":
    main()
