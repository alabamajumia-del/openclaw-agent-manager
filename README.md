# OpenClaw Agent Manager

自动化创建 OpenClaw Agent 并绑定到飞书群组的工具。

## 功能特性

- ✅ 自动创建 Agent 目录结构
- ✅ 生成 models.json 配置
- ✅ 添加 Agent 到 agents.list
- ✅ 创建飞书群组 binding
- ✅ 自动更新 groupAllowFrom 白名单
- ✅ 配置验证和 Gateway 重启
- ✅ 批量操作支持

## 安装

```bash
# 克隆仓库
git clone https://github.com/alabamajumia-del/openclaw-agent-manager.git

# 或直接使用
cp -r openclaw-agent-manager/scripts ~/.openclaw/skills/openclaw-agent-manager/
```

## 使用方法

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

# 批量创建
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
│    配置 GLM-5 模型                                  │
├─────────────────────────────────────────────────────┤
│ 4. 添加到 agents.list                              │
│    id, name, agentDir, model                       │
├─────────────────────────────────────────────────────┤
│ 5. 创建 binding                                    │
│    agentId + match (feishu, accountId)             │
├─────────────────────────────────────────────────────┤
│ 6. 更新 groupAllowFrom                            │
│    自动合并，不覆盖现有群组                          │
├─────────────────────────────────────────────────────┤
│ 7. 保存并验证                                      │
│    openclaw doctor --fix                          │
├─────────────────────────────────────────────────────┤
│ 8. 重启 Gateway                                   │
│    openclaw gateway restart                       │
└─────────────────────────────────────────────────────┘
```

## 验证配置

```bash
# 检查 bindings
openclaw config get bindings | grep <agent_id>

# 检查 groupAllowFrom
openclaw config get channels.feishu.groupAllowFrom

# 检查 Gateway 状态
openclaw gateway status
```

## 注意事项

### ⚠️ 关键配置

1. **bindings** - 路由配置，决定哪个 Agent 处理
2. **groupAllowFrom** - 白名单，允许哪些群组的消息进入

两者缺一不可！

### 常见问题

**Q: Agent 创建成功但无法响应？**
A: 检查 `groupAllowFrom` 是否包含该群组 ID

**Q: 配置文件损坏？**
A: 从 `~/.openclaw/backups/` 恢复备份

## 项目结构

```
openclaw-agent-manager/
├── README.md           # 本文件
├── SKILL.md            # OpenClaw Skill 定义
└── scripts/
    └── create_agent.py # Agent 创建脚本
```

## License

MIT
