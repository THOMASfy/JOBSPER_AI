# 🚀 Jobsper AI - 智能职业助手平台

一个基于 Flask 和 AI 的智能职业助手平台，提供简历优化、AI 聊天助手和模拟面试等功能。

## ✨ 功能特性

### 1. 📄 简历优化
- 上传简历文件（支持 PDF、DOC、DOCX、TXT 格式）
- AI 分析简历与职位描述的匹配度
- 提供关键词差距分析、技能差距分析和改进建议
- 生成专业的简历模板文档

### 2. 💬 AI 聊天助手
- 智能对话系统，基于您的简历内容提供个性化建议
- 支持职业发展、简历优化、求职策略等问题的咨询
- 上下文感知，能够理解您的简历信息

### 3. 🎯 模拟面试
- AI 面试官生成 LeetCode 风格的算法题目
- 支持多种编程语言（Python、Java、JavaScript、C++、C、C#、Go、Rust、Swift、Kotlin）
- 可选择难度级别（简单、中等、困难）
- 提供完整的题目描述、示例、约束条件和提示

### 4. 🔐 用户系统
- 用户登录系统（First Name、Email、Phone Number）
- 会话管理，保护用户隐私
- 个性化用户体验

## 🛠️ 技术栈

- **后端框架**: Flask 3.0.0
- **AI 服务**: Perplexity AI (Sonar Pro)
- **文档处理**: python-docx, PyPDF2, pdfplumber
- **前端**: HTML5, CSS3, JavaScript (原生)
- **会话管理**: Flask Session

## 📋 环境要求

- Python 3.7+
- pip 包管理器

## 🚀 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd Jobsper_AI
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

**验证安装**（可选）：
```bash
python check_dependencies.py
```

这将检查所有必需的依赖是否已正确安装。

### 3. 配置 API 密钥

创建 `api.env` 文件（如果还没有），并添加您的 Perplexity API 密钥：

```env
PERPLEXITY_API=your_perplexity_api_key_here
```

**获取 API 密钥**：
1. 访问 [Perplexity AI](https://www.perplexity.ai/)
2. 注册账号并获取 API 密钥
3. 将密钥添加到 `api.env` 文件中

### 4. 创建必要的文件夹

程序会自动创建以下文件夹（如果不存在）：
- `uploads/` - 存储上传的简历文件
- `output/` - 存储生成的简历模板

## 🎮 使用方法

### 启动服务器

**方法一：使用 Python 命令**
```bash
python app.py
```

**方法二：使用启动脚本（Windows）**
- **PowerShell**: 双击 `start_server.ps1` 或在 PowerShell 中运行：
  ```powershell
  .\start_server.ps1
  ```
- **批处理文件**: 双击 `start_server.bat` 或在命令提示符中运行：
  ```cmd
  start_server.bat
  ```

服务器将在 `http://127.0.0.1:5000` 启动。

### 使用流程

1. **登录**
   - 访问 `http://127.0.0.1:5000`
   - 填写 First Name、Email 和 Phone Number
   - 点击"登录"按钮

2. **简历优化**
   - 切换到"📄 简历优化"标签页
   - 粘贴职位描述
   - 上传简历文件
   - 点击"分析并优化简历"
   - 查看 AI 分析报告并下载优化后的简历模板

3. **AI 聊天**
   - 切换到"💬 AI 聊天助手"标签页
   - 输入您的问题
   - AI 助手会根据您的简历内容提供个性化回答

4. **模拟面试**
   - 切换到"🎯 模拟面试"标签页
   - 选择编程语言和难度级别
   - 点击"生成面试题目"
   - 查看 AI 生成的 LeetCode 风格算法题目

## 📁 项目结构

```
Jobsper_AI/
├── app.py                 # Flask 主应用文件
├── llm.py                 # AI 功能模块（简历分析、聊天、面试题目生成）
├── resume_parser.py       # 简历解析模块
├── resume_generator.py    # 简历生成模块
├── requirements.txt       # Python 依赖列表
├── api.env               # API 密钥配置文件（需要自行创建）
├── README.md             # 项目说明文档
├── .gitignore           # Git 忽略文件配置
├── start_server.bat      # Windows 批处理启动脚本
├── start_server.ps1      # PowerShell 启动脚本
├── check_dependencies.py # 依赖检查脚本
├── templates/            # HTML 模板文件夹
│   ├── login.html        # 登录页面
│   └── dashboard.html    # 主页面（Dashboard）
├── uploads/              # 上传文件存储目录（自动创建）
└── output/              # 输出文件存储目录（自动创建）
```

## 🔧 API 端点

### 用户相关
- `GET /` - 首页（自动重定向到登录或 Dashboard）
- `GET /login` - 登录页面
- `POST /api/login` - 登录 API
- `GET /logout` - 退出登录
- `GET /api/user` - 获取当前用户信息

### 简历相关
- `GET /dashboard` - 主页面（需要登录）
- `POST /api/upload` - 上传并分析简历（需要登录）
- `GET /api/download/<filename>` - 下载生成的简历模板（需要登录）

### AI 功能
- `POST /api/chat` - AI 聊天 API（需要登录）
- `POST /api/interview/question` - 生成面试题目（需要登录）

## ⚙️ 配置说明

### 文件上传限制
- 最大文件大小：16MB
- 支持的文件格式：PDF、DOC、DOCX、TXT

### API 超时设置
- 默认超时时间：300 秒（5 分钟）
- 可根据网络情况调整

## 🐛 常见问题

### 1. ModuleNotFoundError: No module named 'flask_cors'
**解决方案**：
```bash
pip install flask-cors
```
或重新安装所有依赖：
```bash
pip install -r requirements.txt
```

### 2. API Key not found
**解决方案**：
- 确保已创建 `api.env` 文件
- 检查文件中是否包含 `PERPLEXITY_API=your_key_here`
- 确保 API 密钥有效

### 3. 上传文件失败
**解决方案**：
- 检查文件大小是否超过 16MB
- 确保文件格式为 PDF、DOC、DOCX 或 TXT
- 检查 `uploads/` 文件夹权限

### 4. API 请求超时
**解决方案**：
- 检查网络连接
- 尝试减少简历文本长度
- 检查 Perplexity API 服务状态

## 📝 开发说明

### 添加新功能
1. 在 `app.py` 中添加新的路由
2. 如需 AI 功能，在 `llm.py` 中添加相应函数
3. 更新前端模板（`templates/dashboard.html`）

### 修改样式
- 所有样式都在 HTML 文件的 `<style>` 标签中
- 使用 CSS 变量可以方便地修改主题颜色
- 当前主题色：`#667eea` (主色) 和 `#764ba2` (渐变色)

### 依赖管理
- 所有 Python 依赖都在 `requirements.txt` 中
- 添加新依赖后，运行 `pip freeze > requirements.txt` 更新文件
- 安装依赖：`pip install -r requirements.txt`

## 📄 许可证

本项目仅供学习和个人使用。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题或建议，请通过 Issue 反馈。

---

**注意**：使用本平台时，请确保您的 API 密钥安全，不要将 `api.env` 文件提交到公共代码仓库。
