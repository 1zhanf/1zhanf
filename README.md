# 面条进销存应用程序框架

这是一个简易的 Python 进销存框架示例，专门用于记录面条产品的进货、出货与库存情况。项目提供核心业务逻辑与命令行工具，方便后续扩展到 Web 或桌面端应用。

## 功能概览

- 记录进货（数量、单价、时间）
- 记录出货并校验库存
- 自动计算库存的平均成本
- 查询当前库存和历史交易记录
- 使用 JSON 文件持久化数据，易于部署与备份

## 快速开始

1. 创建虚拟环境并安装依赖：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # 如无依赖可跳过
```

2. 运行单元测试，验证核心逻辑：

```bash
pytest
```

3. 使用命令行工具记录交易：

```bash
python -m app.cli purchase 面条 10 4.5
python -m app.cli sale 面条 3 5.5
python -m app.cli inventory
python -m app.cli transactions --product 面条
```

命令默认将数据保存到 `~/.noodle_inventory.json`，可通过 `--data-file` 参数自定义路径。

## 项目结构

```
app/
  __init__.py          # 对外导出服务与存储实现
  models.py            # 数据模型定义
  service.py           # 业务逻辑，处理进货、出货与库存
  storage.py           # 数据持久化接口与文件实现
  cli.py               # 命令行入口

tests/
  test_service.py      # 核心逻辑的单元测试
```

欢迎在此基础上继续扩展，例如增加供应商管理、统计报表或图形化界面等功能。
