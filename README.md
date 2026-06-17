# Excel Splitter - Excel 文件拆分工具

## 1. How to Run

```bash
docker compose up --build -d
```

## 2. Services

| 服务 | 地址 |
|------|------|
| Excel Splitter GUI | http://localhost:8081/vnc.html |

## 3. 测试账号

本应用为桌面工具，无需账号登录。

容器内已预置测试文件：
- `/app/testdata/员工信息表.xlsx` - 10行数据，可按"部门"列拆分
- `/app/testdata/订单数据表.xlsx` - 8行数据，可按"城市"列拆分
- `/app/testdata/示例_97-2003.xls` - Excel 97-2003 格式，用于验证 .xls 读取支持

## 4. 题目内容

使用Python开发一个具有图形用户界面(GUI)的Excel文件拆分工具，该工具应具备以下功能和特性：

1. 文件选择功能：提供图形化界面让用户选择单个Excel文件(.xlsx或.xls格式)进行处理
2. Sheet选择功能：读取并显示所选Excel文件中包含的所有工作表(Sheet)，允许用户选择需要处理的特定Sheet
3. 拆分列选择功能：展示所选Sheet中的所有列标题，允许用户选择作为拆分依据的列
4. 拆分逻辑实现：根据用户选择的拆分列，将原Excel文件中该列内容相同的所有行数据归类，并为每一类创建一个新的Excel文件
5. 文件保存功能：自动在原Excel文件所在目录创建名为"拆分后的文件"的文件夹，并将所有拆分后的Excel文件保存在该文件夹中
6. 进度显示功能：在处理过程中显示进度信息，完成后提示用户操作成功
7. 错误处理机制：对文件打开失败、Sheet不存在、列选择错误等异常情况进行捕获和处理，并给出友好的错误提示

工具应使用易于维护的代码结构，确保中文显示正常，界面简洁直观，操作流程顺畅。

---

## 项目简介

Excel Splitter 是一个便捷的数据处理工具，可以帮助用户将大型 Excel 文件按照指定列的值进行拆分，生成多个独立的 Excel 文件。通过 Docker 容器化部署，用户可在浏览器中直接操作 GUI 界面。

### 主要功能

- 支持 .xlsx 和 .xls 格式
- 自动识别工作表和列标题
- 按列值智能拆分数据
- 实时进度显示
- 完善的错误处理

## 技术栈

| 模块 | 技术 |
|------|------|
| 语言 | Python 3.11 |
| GUI 框架 | tkinter + ttkbootstrap |
| Excel 处理 | pandas + openpyxl + xlrd |
| 容器化 | Docker + Supervisor |
| 远程桌面 | Xvfb + X11vnc + noVNC |

## 项目结构

```
.
├── app/                       # 应用代码
│   ├── main.py               # 程序入口
│   ├── gui/                  # GUI 模块
│   │   ├── main_window.py    # 主窗口
│   │   └── components.py     # UI 组件
│   ├── core/                 # 核心逻辑
│   │   └── excel_processor.py
│   └── utils/                # 工具函数
├── docker/                   # Docker 配置
│   ├── supervisord.conf      # 进程管理
│   └── startup.sh            # 启动脚本
├── docs/                     # 文档
│   ├── Requirements.md       # 需求规格
│   ├── Roadmap.md           # 开发路线
│   └── SelfTestReport.md    # 自测报告
├── testdata/                 # 测试数据 (挂载目录)
│   ├── 员工信息表.xlsx
│   └── 订单数据表.xlsx
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## 使用说明

1. 执行 `docker compose up --build -d` 启动服务
2. 浏览器打开 http://localhost:8081/vnc.html
3. 点击 "浏览..." 选择 Excel 文件（测试文件在 `/app/testdata/`）
4. 选择要处理的工作表（Sheet）
5. 选择作为拆分依据的列
6. 点击 "开始拆分"
7. 拆分后的文件保存在原文件目录下的 "拆分后的文件" 文件夹中

## 验证拆分结果

由于 `testdata` 目录是双向挂载的，拆分后的文件会自动同步到主机：

```bash
# 查看拆分结果
ls ./testdata/拆分后的文件/
```

## 冲突解决日志

| 冲突点 | AI 分析 | 用户决策 |
|--------|---------|----------|
| 桌面GUI vs Docker交付 | 采用 VNC + noVNC 方案映射到浏览器 | 确认采纳 |
| VNC无法传输文件 | 使用卷挂载实现双向同步 | 确认采纳 |
| Sheet选择交互优化 | 单Sheet时自动触发列加载 | 确认采纳 |
