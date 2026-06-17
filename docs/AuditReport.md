# AuditReport - Excel 文件拆分工具

## 审计元信息

- 审计时间: 2026-02-07 22:35:33
- 审计对象: 当前工程（Docker + noVNC 暴露 GUI）
- 审计依据: 用户提供的原始题目文本（见本文末“题目内容”）

---

## 1. Hard Thresholds（硬性门槛）

### 1.1 Docker 一键启动（No-Mod）: **Yes**

**证据**

- `docker compose up --build -d` 可启动并保持运行（容器状态为 healthy）。
- 运行态证据（摘录）:
  - `excel-splitter|Up 8 minutes (healthy)|0.0.0.0:8081->6080/tcp, [::]:8081->6080/tcp`

**说明**

- 本项目为桌面 GUI 工具，为满足 Docker 交付标准，采用 Xvfb + x11vnc + noVNC，将 GUI 映射为浏览器可访问页面。

### 1.2 localhost 可访问服务: **Yes**

**证据**

- `http://localhost:8081/vnc.html` 返回 HTTP 200。
- 启动日志包含明确成功标记:
  - `Startup Success!`
  - `[INFO] 应用程序已启动`

### 1.3 主题一致性（Topic Consistency）: **Yes**

**证据**

- 工程核心功能与题目一致：GUI 选择 Excel → 选择 Sheet → 选择列 → 拆分输出 Excel 文件。
- 关键实现文件:
  - `app/gui/main_window.py`（流程与交互）
  - `app/core/excel_processor.py`（读取/拆分/写入）

---

## 2. Completeness（完整性）

结论: **Partial（整体满足，少量边界未显式覆盖/验证）**

### 2.1 功能点覆盖核对

1) 文件选择功能（.xlsx/.xls）: **Yes**

- UI 文件选择器声明支持 `*.xlsx *.xls`（`app/gui/components.py`）。
- 后端校验支持扩展名 `.xlsx/.xls`（`ExcelProcessor.supported_extensions`）。

2) Sheet 选择功能: **Yes**

- 通过 `pandas.ExcelFile(...).sheet_names` 读取工作表列表（`ExcelProcessor.get_sheet_names`）。
- UI 下拉框展示并选择；单 Sheet 时自动带入并触发列加载（`SheetSelector.set_sheets` 已优化）。

3) 拆分列选择功能: **Yes**

- 通过 `pd.read_excel(..., nrows=0)` 获取列标题（`ExcelProcessor.get_columns`）。
- UI 下拉框展示列标题并允许选择（`ColumnSelector`）。

4) 拆分逻辑实现: **Yes**

- 按列值分组：以 `df[column].dropna().unique()` 获取唯一值，再用 `df[df[column]==value]` 过滤写出（`ExcelProcessor.split_excel`）。
- 写出文件包含表头 + 该组行数据（pandas 写 Excel 保留列标题）。

5) 文件保存功能: **Yes**

- 输出目录固定为 `{原文件目录}/拆分后的文件`，并 `exist_ok=True` 创建（`ExcelProcessor.split_excel`）。

6) 进度显示功能: **Yes**

- 进度回调将阶段信息推送到 UI 进度条与状态文本（`main_window.py` 的 `on_progress` → `ProgressDisplay.update_progress`）。
- 完成后弹窗提示成功（`_on_split_complete`）。

7) 错误处理机制: **Yes**

**证据（运行时可复现）**

- 文件不存在: `FileNotFoundError: 文件不存在: ...`
- Sheet 不存在: `OSError: 无法读取工作表 '不存在的Sheet' ... not found`
- 列不存在: `ValueError: 列 '不存在的列' 不存在于工作表中`
- GUI 层对异常统一弹窗提示（`Messagebox.show_error/show_warning`）。

### 2.2 备注（导致 Partial 的点）

- `.xls` 读取链路依赖 `xlrd==2.0.1`，工程已安装该依赖，但本次审计未提供真实 `.xls` 测试样本做端到端验证（仅确认依赖存在与代码路径支持）。因此此项建议在后续补一份 `.xls` 样例验证。
- 拆分列为空值（NaN）会被 `dropna()` 排除，不会生成“空值组”文件；题目未明确要求是否应包含空值组，但这属于潜在边界差异。

---

## 3. Architecture（架构）

结论: **Yes**

**证据**

- 代码模块化、职责分离清晰:
  - `app/gui/`：窗口与组件（`main_window.py`, `components.py`）
  - `app/core/`：业务逻辑（`excel_processor.py`）
  - `docker/`：运行时进程与启动脚本（`supervisord.conf`, `startup.sh`）
- GUI 与业务逻辑通过 `ExcelProcessor` 解耦，维护成本较低。

**可改进点（不影响当前题目验收）**

- 可增加最小单元测试（例如对 `split_excel` 的分组与文件名清洗行为）。

---

## 4. Engineering Details（工程细节）

结论: **Partial**

**优点（Yes 证据）**

- 输出文件名做了非法字符清洗（`_sanitize_filename`），降低跨平台风险。
- 拆分在后台线程执行，避免 GUI 卡死（`threading.Thread(... daemon=True)`）。
- Docker 运行日志有明确“Startup Success/访问地址”标记，便于运维定位。
- 健康检查使用 Python `urllib.request`，避免容器内缺少 `curl`（`Dockerfile`）。

**不足（导致 Partial 的点）**

- 对“文件被占用/权限不足”等写入失败场景，核心逻辑当前以 `print([WARNING]...)` 跳过单文件写入，并最终仍可能提示整体成功；更严谨的做法是汇总失败列表并在完成弹窗中提示“部分失败”。
- 进度计算以 0~100 的抽象百分比为主，未直接展示“已完成/总分组数”作为 UI 主信息（不过已有 `({i+1}/{total})` 文本提示）。

---

## 5. Prompt Alignment（需求理解与适配度）

结论: **Yes**

**证据**

- 按题目 7 条逐一实现，无额外业务偏移。
- 面对“桌面 GUI vs Docker 交付”的天然矛盾，采用 noVNC 方案实现浏览器访问，仍保持 GUI 工具属性，属于合理适配而非范围漂移。
- 针对“VNC 无法传输文件”的现实问题，使用 `./testdata:/app/testdata` 卷挂载，并在工程目录预置 2 个 Excel 文件，确保连上 VNC 后可直接浏览选择打开。

---

## 6. Aesthetics（美观度）

结论: **Yes**

**证据**

- 使用 `ttkbootstrap` 主题（cosmo），并对标题、步骤、按钮样式、进度条进行统一视觉配置（`main_window.py`, `components.py`）。
- 中文字体配置与容器内中文字体包（`fonts-noto-cjk` 等）提升中文显示稳定性（`Dockerfile`）。

---

## 审计附录 A：可复现实证（本机/容器）

### A.1 预置测试文件

- 主机目录: `/Users/xavskye/workspace/Projects/Alkaid/label-02674/testdata`
- 文件:
  - `员工信息表.xlsx`（Sheet: `员工数据`，列: `部门/姓名/工号/薪资/入职日期`）
  - `订单数据表.xlsx`（Sheet: `订单明细`，列包含 `城市`）

### A.2 拆分结果（验证输出可提取/可见）

- 主机输出目录: `/Users/xavskye/workspace/Projects/Alkaid/label-02674/testdata/拆分后的文件`
- 现存输出文件（示例）:
  - `销售部.xlsx`（3 行）
  - `北京.xlsx`（4 行）
  - 以及 `技术部/人事部/财务部/杭州/深圳` 等文件

---

## 题目内容（审计依据）

使用Python开发一个具有图形用户界面(GUI)的Excel文件拆分工具，该工具应具备以下功能和特性： 

1. 文件选择功能：提供图形化界面让用户选择单个Excel文件(.xlsx或.xls格式)进行处理 
2. Sheet选择功能：读取并显示所选Excel文件中包含的所有工作表(Sheet)，允许用户选择需要处理的特定Sheet 
3. 拆分列选择功能：展示所选Sheet中的所有列标题，允许用户选择作为拆分依据的列 
4. 拆分逻辑实现：根据用户选择的拆分列，将原Excel文件中该列内容相同的所有行数据归类，并为每一类创建一个新的Excel文件 
5. 文件保存功能：自动在原Excel文件所在目录创建名为"拆分后的文件"的文件夹，并将所有拆分后的Excel文件保存在该文件夹中 
6. 进度显示功能：在处理过程中显示进度信息，完成后提示用户操作成功 
7. 错误处理机制：对文件打开失败、Sheet不存在、列选择错误等异常情况进行捕获和处理，并给出友好的错误提示 

工具应使用易于维护的代码结构，确保中文显示正常，界面简洁直观，操作流程顺畅。

