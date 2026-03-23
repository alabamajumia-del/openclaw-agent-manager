#!/usr/bin/env python3
"""
OpenClaw Agent Manager - 创建和管理 Agent 并绑定到飞书群组
用法: python3 create_agent.py <agent_id> <agent_name> <group_id> [model]
"""

import json
import os
import shutil
import sys
import subprocess
from pathlib import Path

OPENCLAW_CONFIG = os.path.expanduser("~/.openclaw/openclaw.json")
OPENCLAW_AGENTS = os.path.expanduser("~/.openclaw/agents")
BACKUP_DIR = os.path.expanduser("~/.openclaw/backups")

def backup_config():
    """备份当前配置"""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    backup_file = f"{BACKUP_DIR}/openclaw.json.backup.{subprocess.run(['date', '+%Y%m%d_%H%M%S'], capture_output=True, text=True).stdout.strip()}"
    shutil.copy(OPENCLAW_CONFIG, backup_file)
    print(f"✅ 配置已备份: {backup_file}")
    return backup_file

def load_config():
    """加载配置"""
    with open(OPENCLAW_CONFIG, 'r') as f:
        return json.load(f)

def save_config(config):
    """保存配置"""
    with open(OPENCLAW_CONFIG, 'w') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print("✅ 配置已保存")

def create_agent_dir(agent_id):
    """创建 Agent 目录结构"""
    agent_dir = Path(OPENCLAW_AGENTS) / agent_id
    agent_subdirs = ["agent", "sessions"]
    
    for subdir in agent_subdirs:
        (agent_dir / subdir).mkdir(parents=True, exist_ok=True)
    
    print(f"✅ Agent 目录已创建: {agent_dir}")
    return str(agent_dir)

def create_models_json(agent_dir, model="glm-5"):
    """创建 models.json"""
    models = {
        "providers": {
            "zai": {
                "baseUrl": "https://api.z.ai/api/coding/paas/v4",
                "api": "openai-completions",
                "models": [
                    {
                        "id": "glm-5",
                        "name": "GLM-5",
                        "reasoning": True,
                        "input": ["text"],
                        "cost": {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0},
                        "contextWindow": 204800,
                        "maxTokens": 131072,
                        "api": "openai-completions"
                    }
                ],
                "apiKey": os.environ.get("ZAI_API_KEY", "")
            }
        }
    }
    
    models_file = Path(agent_dir) / "agent" / "models.json"
    with open(models_file, 'w') as f:
        json.dump(models, f, indent=2)
    print(f"✅ models.json 已创建: {models_file}")

def add_agent_to_list(config, agent_id, agent_name, agent_dir, model="zai/glm-5"):
    """添加 Agent 到 agents.list"""
    agents_list = config.get("agents", {}).get("list", [])
    
    # 检查是否已存在
    if any(a.get("id") == agent_id for a in agents_list):
        print(f"⚠️ Agent '{agent_id}' 已存在于 agents.list")
        return False
    
    agents_list.append({
        "id": agent_id,
        "name": agent_name,
        "agentDir": agent_dir,
        "model": model
    })
    
    if "agents" not in config:
        config["agents"] = {}
    config["agents"]["list"] = agents_list
    print(f"✅ Agent '{agent_id}' 已添加到 agents.list")
    return True

def add_binding(config, agent_id, group_id):
    """添加 binding
    
    注意：群组必须使用 peer 字段，不能使用 accountId
    """
    bindings = config.get("bindings", [])
    
    # 检查是否已存在
    if any(b.get("agentId") == agent_id for b in bindings):
        print(f"⚠️ Agent '{agent_id}' 的 binding 已存在")
        return False
    
    # 群组使用 peer 字段
    bindings.append({
        "type": "route",
        "agentId": agent_id,
        "match": {
            "channel": "feishu",
            "peer": {
                "kind": "group",
                "id": group_id
            }
        }
    })
    
    config["bindings"] = bindings
    print(f"✅ Binding 已添加: {agent_id} -> {group_id}")
    return True

def update_group_allow_from(config, group_id):
    """更新 groupAllowFrom 白名单"""
    group_allow_from = config.get("channels", {}).get("feishu", {}).get("groupAllowFrom", [])
    
    if group_id in group_allow_from:
        print(f"⚠️ 群组 {group_id} 已在 groupAllowFrom 中")
        return False
    
    group_allow_from.append(group_id)
    
    if "channels" not in config:
        config["channels"] = {}
    if "feishu" not in config["channels"]:
        config["channels"]["feishu"] = {}
    config["channels"]["feishu"]["groupAllowFrom"] = group_allow_from
    
    print(f"✅ groupAllowFrom 已更新，包含 {len(group_allow_from)} 个群组")
    return True

OPENCLAW_BIN = os.path.expanduser("~/.npm-global/bin/openclaw")

def restart_gateway():
    """重启 Gateway"""
    try:
        result = subprocess.run(
            [OPENCLAW_BIN, "gateway", "restart"],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            print("✅ Gateway 重启成功")
            return True
        else:
            print(f"⚠️ Gateway 重启返回: {result.returncode}")
            return False
    except Exception as e:
        print(f"⚠️ Gateway 重启失败: {e}")
        return False

def validate_config():
    """验证配置"""
    try:
        result = subprocess.run(
            [OPENCLAW_BIN, "doctor", "--fix"],
            capture_output=True,
            text=True,
            timeout=60
        )
        if "Config invalid" in result.stdout or "Config invalid" in result.stderr:
            print("❌ 配置验证失败")
            return False
        print("✅ 配置验证通过")
        return True
    except Exception as e:
        print(f"⚠️ 验证过程出错: {e}")
        return True  # 不阻塞流程

def main():
    if len(sys.argv) < 4:
        print("用法: python3 create_agent.py <agent_id> <agent_name> <group_id> [model]")
        print("示例: python3 create_agent.py my-agent 我的助手 oc_xxx glm-5")
        sys.exit(1)
    
    agent_id = sys.argv[1]
    agent_name = sys.argv[2]
    group_id = sys.argv[3]
    model = sys.argv[4] if len(sys.argv) > 4 else "zai/glm-5"
    
    print("=" * 60)
    print(f"🚀 开始创建 Agent: {agent_id}")
    print(f"   名称: {agent_name}")
    print(f"   群组: {group_id}")
    print(f"   模型: {model}")
    print("=" * 60)
    
    # 1. 备份配置
    print("\n📦 步骤 1: 备份配置")
    backup_config()
    
    # 2. 加载配置
    print("\n📋 步骤 2: 加载配置")
    config = load_config()
    
    # 3. 创建 Agent 目录
    print("\n📁 步骤 3: 创建 Agent 目录")
    agent_dir = create_agent_dir(agent_id)
    
    # 4. 创建 models.json
    print("\n⚙️ 步骤 4: 创建 models.json")
    create_models_json(agent_dir, model)
    
    # 5. 添加 Agent 到列表
    print("\n➕ 步骤 5: 添加 Agent 到 agents.list")
    add_agent_to_list(config, agent_id, agent_name, agent_dir, model)
    
    # 6. 添加 Binding
    print("\n🔗 步骤 6: 添加 Binding")
    add_binding(config, agent_id, group_id)
    
    # 7. 更新 groupAllowFrom
    print("\n🛡️ 步骤 7: 更新 groupAllowFrom")
    update_group_allow_from(config, group_id)
    
    # 8. 保存配置
    print("\n💾 步骤 8: 保存配置")
    save_config(config)
    
    # 9. 验证配置
    print("\n✓ 步骤 9: 验证配置")
    validate_config()
    
    # 10. 重启 Gateway
    print("\n🔄 步骤 10: 重启 Gateway")
    restart_gateway()
    
    print("\n" + "=" * 60)
    print("✅ Agent 创建完成!")
    print("=" * 60)
    print(f"\n验证命令:")
    print(f"  openclaw config get bindings | grep {agent_id}")
    print(f"\n测试: 在飞书群组 {group_id} 中 @{agent_name} 测试")

if __name__ == "__main__":
    main()
