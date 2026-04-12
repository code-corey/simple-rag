# 页面设计文档（Desktop First）

## 全局设计规范（所有页面共用）

### Layout

* 框架：桌面端优先，整体采用“顶部导航 + 内容区”的经典后台布局。

* 栅格与间距：使用 Ant Design Grid（24 栅格），内容区最大宽度建议 1200–1440px；主要模块间距 16/24px。

* 响应式：>=1200px 为默认；768–1199px 缩紧侧边留白；<768px 可降级为单列（但不作为优先适配目标）。

### Meta Information（默认）

* title：Local-Folder-RAG

* description：本地文件夹解析入库，基于 RAG 的检索增强对话。

* Open Graph：

  * og:title = Local-Folder-RAG

  * og:description = 本地资料一键入库，可问答检索

  * og:type = website

### Global Styles（Design Tokens）

* 背景色：#F5F7FA（页面背景）；卡片背景 #FFFFFF

* 主色（Theme）：Ant Design 默认蓝（#1677FF）

* 字体：系统字体优先（Windows：Segoe UI/微软雅黑），正文 14px，标题 16/20/24px

* 按钮：

  * Primary：#1677FF，hover 轻微加深

  * Danger：用于“停止/取消任务”

* 链接：与主色一致；hover 下划线

* 状态色：success #52C41A / warning #FAAD14 / error #FF4D4F

* 动效：仅使用轻量过渡（150–200ms），避免影响流式输出性能

### 通用组件

* 顶部导航（Header）：Logo + 产品名；主导航 Tabs（工作台/对话/设置）；右侧“系统状态”小圆点（健康检查聚合）。

* 通知：使用 Antd message/notification 展示任务启动、失败、保存成功等。

***

## 页面 1：工作台（入库）

### Layout

* 采用双列布局（CSS Grid 或 Flex）：左侧“入库发起/运行状态”，右侧“任务列表/错误明细”。

* 左列宽 360–420px，右列自适应。

### Meta Information

* title：工作台 - Local-Folder-RAG

* description：选择本地文件夹并解析入库，查看进度与错误。

### Page Structure

1. 顶部：页面标题 + 简短说明
2. 中部：左侧操作卡片（发起入库、启动向导）；右侧任务与详情
3. 底部：可选的提示区（常见问题/注意事项）

### Sections & Components

#### A. 入库发起卡片（左）

* 表单区（Antd Form）：

  * 文件夹路径输入框（Input，支持粘贴路径）

  * “选择文件夹”按钮（若浏览器限制无法原生选目录，则提供路径粘贴为主；允许拖拽显示为可选增强）

  * 入库参数（折叠面板 Collapse）：

    * 切片大小/重叠（默认值即可）

    * top\_k 默认（仅展示，不强迫用户理解）

* 主操作：

  * Primary Button：开始解析入库

  * Secondary：清空

* 校验与反馈：路径为空/非法时阻止提交；成功启动后显示 task\_id。

#### B. 运行状态与“一键启动向导”（左）

* 状态列表（List）：Milvus、Embedding、Backend API 三项，显示 up/down。

* “一键启动”区域（Card）：

  * Primary Button：启动（本地脚本/命令触发入口）

  * Danger Button：停止

  * 命令提示（Typography.Paragraph + copyable）：展示可复制命令（例如 docker compose up 等）

* 失败态：

  * 显示缺失依赖与建议（例如“Milvus 未启动”）

#### C. 入库任务列表（右上）

* 表格（Table）：列包含任务创建时间、folder\_path、status、stage、progress、error\_count、操作。

* 行操作：查看详情、取消、重试（根据状态显示）。

* 进度：Progress 组件；stage 以 Tag 展示。

#### D. 任务详情与错误明细（右下）

* 详情面板（Drawer 或 Tabs）：

  * 摘要：文件数、chunk 数、耗时

  * 错误：按文件聚合的错误列表（Collapse），每条错误支持复制

* 交互：点击任务行打开详情；关闭后保留选中状态。

***

## 页面 2：RAG 对话

### Layout

* 三栏布局（桌面端）：

  * 左：会话列表（260–300px）

  * 中：聊天消息流（自适应）

  * 右：引用/检索上下文（320–380px，可折叠）

### Meta Information

* title：对话 - Local-Folder-RAG

* description：基于本地知识库的检索增强对话，可选联网搜索。

### Page Structure

1. 顶部：会话标题与工具栏
2. 中部：消息区（滚动）
3. 底部：输入区（固定）
4. 右侧：引用与检索信息

### Sections & Components

#### A. 会话列表（左）

* 新建会话按钮（Primary + 图标）。

* 会话项（List）：显示标题、最近更新时间；支持重命名（Inline edit）。

#### B. 聊天工具栏（中上）

* 联网开关（Switch）：enable\_web\_search。

* top\_k 选择（Select，提供 3/5/8 等预设）。

* 当前模型提示（Tag）：读取“激活模型”的名称。

#### C. 消息流（中）

* 消息气泡：User/Assistant 区分；assistant 支持 Markdown 渲染。

* 流式输出：SSE 分片实时追加；提供“停止生成”按钮。

* 异常态：LLM 调用失败时展示可读错误与重试入口。

#### D. 输入区（中下，固定）

* 多行输入（TextArea，自适应高度 2–6 行）。

* 发送按钮（Primary）与快捷键提示（Enter 发送，Shift+Enter 换行）。

#### E. 引用与上下文（右，可折叠）

* Tabs：

  * “本地引用”：按 chunk 列表展示 source\_path + preview + score

  * “联网结果”（仅开启且有结果时）：展示来源标题/摘要/链接

* 点击引用：弹出 Drawer 显示更长片段（若后端支持）。

***

## 页面 3：模型与系统配置

### Layout

* 左侧锚点（Anchor）+ 右侧内容区的单页设置布局。

* 内容区使用多 Card 分区：LLM、Embedding、Milvus、健康检查。

### Meta Information

* title：设置 - Local-Folder-RAG

* description：管理模型配置与系统依赖连接。

### Page Structure

1. 模型配置管理
2. Embedding 配置
3. Milvus 配置
4. 健康检查与诊断

### Sections & Components

#### A. LLM 配置管理

* 配置列表表格（Table）：name、base\_url、model、temperature、is\_active、操作。

* 新增/编辑弹窗（Modal + Form）：

  * api\_key 输入为 Password；保存后仅展示脱敏（api\_key\_masked）。

* 激活切换：Radio/按钮“设为当前使用”；切换成功后全局顶部 Tag 同步更新。

#### B. Embedding 服务配置

* 表单：服务地址（URL）、模型名（字符串）。

* “连通性测试”按钮：展示延迟/失败原因。

#### C. Milvus 配置

* 表单：host、port、collection 名。

* “连通性测试”按钮：校验 collection 是否存在；若不存在提示创建/初始化（仅提示，不强制）。

#### D. 健康检查与诊断

* 聚合状态面板（Descriptions + Tag）：Milvus/Embedding/LLM。

* 诊断输出（Alert/Collapse）：提供针对性建议（例如“检查 base\_url 是否可达、API Key 是否有效”）。

