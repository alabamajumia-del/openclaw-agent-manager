# OpenClaw Agent Manager

🛠️ 自动化创建 OpenClaw Agent 并绑定到飞书群组的工具。

## 功能特性

- ✅ 自动创建 Agent 目录结构
- ✅ 生成 models.json 配置（GLM-5）
- ✅ 添加 Agent 到 agents.list
- ✅ 创建飞书群组 binding（使用 peer 字段）
- ✅ 自动更新 groupAllowFrom 白名单
- ✅ 配置验证和 Gateway 重启
- ✅ 批量操作支持

## 安装

```bash
# 克隆仓库
git clone https://github.com/alabamajumia-del/openclaw-agent-manager.git

# 安装到本地 OpenClaw
mkdir -p ~/.openclaw/skills/openclaw-agent-manager
cp -r openclaw-agent-manager/* ~/.openclaw/skills/openclaw-agent-manager/
```

## 快速开始

### 基本语法

```bash
python3 create_agent.py <agent_id> <agent_name> <group_id> [model]
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `agent_id` | ✅ | Agent ID（小写字母、数字、连字符） |
| `agent_name` | ✅ | Agent 显示名称 |
| `group_id` | ✅ | 飞书群组 ID（oc_xxx 格式）|
| `model` | ❌ | 模型，默认 `glm-5` |

### 示例

```bash
# 创建最简单的 Agent
python3 create_agent.py my-agent 我的助手 oc_xxx

# 指定模型
python3 create_agent.py analyst 分析助手 oc_yyy glm-5

# 批量创建多个 Agent
python3 create_agent.py collector 数据收集 oc_zzz glm-5
python3 create_agent.py reporter 报告生成 oc_aaa glm-5
```

## 工作流程

```
┌─────────────────────────────────────────────────────┐
│ 1. 备份配置                                         │
│    ~/.openclaw/backups/openclaw.json.backup.日期时间  │
├─────────────────────────────────────────────────────┤
│ 2. 创建目录结构                                       │
│    agents/<agent_id>/{agent/,sessions/}             │
├─────────────────────────────────────────────────────┤
│ 3. 生成 models.json                                 │
│    配置 GLM-5 模型（peer.kind=group）               │
├─────────────────────────────────────────────────────┤
│ 4. 添加到 agents.list                              │
│    id, name, agentDir, model                       │
├─────────────────────────────────────────────────────┤
│ 5. 创建 binding                                    │
│    agentId + match (feishu, peer.group)            │
├─────────────────────────────────────────────────────┤
│ 6. 更新 groupAllowFrom                            │
│    自动合并，不覆盖现有群组                          │
├─────────────────────────────────────────────────────┤
│ 7. 保存并验证                                      │
│    openclaw doctor --fix                          │
├─────────────────────────────────────────────────────┤
│ 8. 重启 Gateway                                   │
│    systemctl --user restart openclaw-gateway       │
└─────────────────────────────────────────────────────┘
```

## 配置说明

### Binding 路由

OpenClaw 通过 binding 决定哪个 Agent 处理消息：

```json
{
  "type": "route",
  "agentId": "my-agent",
  "match": {
    "channel": "feishu",
    "peer": {
      "kind": "group",
      "id": "oc_xxx"
    }
  }
}
```

**⚠️ 重要：群组必须使用 `peer` 字段**

| 消息类型 | 正确配置 | 错误配置 |
|---------|---------|---------|
| 群组 | `peer.kind="group"` + `peer.id` | `accountId` |
| 私聊 | `accountId` | - |

### groupAllowFrom 白名单

飞书群组需要在白名单中才能被处理：

```json
{
  "channels": {
    "feishu": {
      "groupPolicy": "allowlist",
      "groupAllowFrom": ["oc_xxx", "oc_yyy"]
    }
  }
}
```

## 验证配置

创建完成后，运行以下命令验证：

```bash
# 1. 检查 Gateway 状态
systemctl --user status openclaw-gateway

# 2. 检查 bindings
cat ~/.openclaw/openclaw.json | python3 -c "import json,sys; d=json.load(sys.stdin); [print(b['agentId'], '->', b['match']) for b in d.get('bindings',[])]"

# 3. 检查日志
journalctl --user -u openclaw-gateway -f

# 4. 测试 Agent
# 在飞书群组中 @mention Agent 名称测试
```

## 故障排查

### Agent 无法响应消息

1. **检查 binding 配置**
   ```bash
   cat ~/.openclaw/openclaw.json | grep -A5 "agentId"
   ```

2. **检查 groupAllowFrom**
   ```bash
   cat ~/.openclaw/openclaw.json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('channels',{}).get('feishu',{}).get('groupAllowFrom',[]))"
   ```

3. **检查飞书 Bot 是否在群组中**
   - 打开飞书群组 → 设置 → 群机器人
   - 确认 Bot 已添加

4. **重启 Gateway**
   ```bash
   systemctl --user restart openclaw-gateway
   ```

### 配置文件损坏

从备份恢复：
```bash
ls ~/.openclaw/backups/
cp ~/.openclaw/backups/openclaw.json.backup.xxx ~/.openclaw/openclaw.json
systemctl --user restart openclaw-gateway
```

## 项目结构

```
openclaw-agent-manager/
├── README.md           # 本文件
├── SKILL.md            # OpenClaw Skill 定义
└── scripts/
    └── create_agent.py # Agent 创建脚本
```

## 相关文档

- [OpenClaw 文档](https://docs.openclaw.ai)
- [飞书 Channel 配置](https://docs.openclaw.ai/channels/feishu)
- [Channel Routing](https://docs.openclaw.ai/channels/channel-routing)

## License

MIT
