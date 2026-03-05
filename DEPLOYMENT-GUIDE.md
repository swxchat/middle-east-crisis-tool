# 中东冲突影响分析工具 - 部署指南

## 🚀 快速部署方案（选择一种）

### 方案A：Vercel部署（最推荐，5分钟完成）
**优点**：免费、自动HTTPS、全球CDN、无需服务器管理
**缺点**：需要GitHub账号

**步骤**：
1. **创建GitHub仓库**
   ```bash
   cd workspace/projects/middle-east-crisis-tool
   git init
   git add .
   git commit -m "Initial commit"
   # 在GitHub创建新仓库，按提示推送
   ```

2. **部署到Vercel**
   - 访问 https://vercel.com
   - 用GitHub登录
   - 点击"New Project"
   - 选择你刚创建的仓库
   - 配置：
     - **Framework Preset**: Other
     - **Build Command**: 留空
     - **Output Directory**: .
     - **Install Command**: pip install -r requirements.txt
   - 点击"Deploy"

3. **配置环境变量**
   部署完成后，在Vercel项目设置中：
   - 进入Settings → Environment Variables
   - 添加：
     ```
     OPENAI_API_KEY=sk-your-key-here
     PORT=8000
     ```

4. **获取公网链接**
   - 部署完成后，Vercel会提供类似 `https://your-project.vercel.app` 的链接
   - 用这个链接替换小红书/知乎内容中的 `http://your-deployment-url-here`

### 方案B：PythonAnywhere（简单，免费版有限制）
**优点**：专门托管Python应用，有免费套餐
**缺点**：免费版有访问限制

**步骤**：
1. **注册PythonAnywhere**：https://www.pythonanywhere.com
2. **上传文件**：
   - 在"Files"页面上传整个项目文件夹
3. **创建虚拟环境**：
   ```bash
   mkvirtualenv middle-east-tool --python=python3.9
   pip install -r requirements.txt
   ```
4. **创建Web应用**：
   - 在"Web"页面创建新应用
   - 选择"Manual configuration"
   - 设置WSGI配置文件：
     ```python
     import sys
     path = '/home/你的用户名/middle-east-crisis-tool'
     if path not in sys.path:
         sys.path.append(path)
     
     from server import app as application
     ```
5. **配置环境变量**：
   - 在Web应用的"Environment variables"设置OPENAI_API_KEY
6. **重启应用**，获取链接

### 方案C：本地+ngrok（最快测试，无需注册）
**优点**：最快启动，适合临时测试
**缺点**：链接8小时失效，需要电脑一直开着

**步骤**：
1. **安装ngrok**
   ```bash
   # 下载 ngrok：https://ngrok.com/download
   # 或使用 Chocolatey (Windows)
   choco install ngrok
   ```

2. **启动本地服务器**
   ```bash
   cd workspace/projects/middle-east-crisis-tool
   python server.py
   # 保持终端运行
   ```

3. **启动ngrok隧道**
   ```bash
   ngrok http 8000
   ```
   ngrok会显示公网链接，如：`https://abc123.ngrok.io`

4. **使用链接**
   用ngrok链接替换内容中的占位链接

### 方案D：Replit（完全在线开发）
**优点**：全在线，无需本地环境
**缺点**：免费版应用会休眠

**步骤**：
1. 访问 https://replit.com
2. 创建新Python项目
3. 上传所有文件
4. 在Secrets中设置OPENAI_API_KEY
5. 点击Run，获取链接

## 🔧 环境配置

### 必须配置的环境变量
创建 `.env` 文件（或直接在部署平台设置）：
```env
# OpenAI配置（必须）
OPENAI_API_KEY=sk-your-key-here

# 服务器配置（可选）
PORT=8000
DEBUG=False  # 生产环境设为False
FREE_DAILY_LIMIT=3

# 模型选择（可选）
OPENAI_MODEL=gpt-3.5-turbo  # 或 gpt-4
```

### 获取OpenAI API Key
1. 访问 https://platform.openai.com/api-keys
2. 登录/注册账号
3. 点击"Create new secret key"
4. 复制密钥，保存好（只显示一次）

## 📱 内容发布前的准备

### 1. 更新内容中的链接
在所有发布内容中，替换以下占位符：
- `http://your-deployment-url-here` → 你的实际部署链接
- 知乎文章中：更新工具链接部分
- 小红书内容中：更新个人简介链接

### 2. 测试工具功能
部署完成后，测试：
- [ ] 首页能正常打开
- [ ] 分析功能能使用（选择行业，点击分析）
- [ ] 能正常生成分析报告
- [ ] 升级提示能正常显示

### 3. 配置OpenAI API
确保OpenAI API Key：
- [ ] 已正确设置
- [ ] 有足够的额度（新账号有$5免费额度）
- [ ] API能正常调用

## 🎯 发布流程

### 第1步：部署（现在开始，目标30分钟内完成）
1. 选择部署方案（推荐Vercel）
2. 完成部署，获取公网链接
3. 测试工具所有功能

### 第2步：内容准备（同时进行）
1. 用实际链接更新：
   - `zhihu-article.md` 中的工具链接
   - `xiaohongshu-content.md` 中的个人简介链接
2. 准备小红书封面图片（可用Canva制作）

### 第3步：发布内容（热点窗口期3-7天，必须快）
**小红书发布计划**：
- 今天19:00：笔记1（痛点共鸣）
- 今天20:00：笔记2（解决方案）
- 今天21:00：笔记3（效果对比）
- 明天10:00：笔记4（实用指南）
- 明天19:00：笔记5（专业分析）

**知乎发布**：
- 今天下午发布完整文章
- 在相关话题下回答问题引流

### 第4步：运营互动（持续进行）
1. 及时回复小红书评论
2. 引导用户使用工具
3. 收集用户反馈
4. 监控数据指标

## 📊 数据监控

### 需要监控的关键指标
| 指标 | 目标（24小时） | 监控方法 |
|------|---------------|----------|
| 工具访问量 | >1000 | 服务器日志/Google Analytics |
| 完成分析数 | >200 | 数据库统计 |
| 小红书阅读量 | >5000/条 | 小红书后台 |
| 小红书互动率 | >5% | （点赞+收藏+评论）/阅读量 |
| 付费转化 | >10人 | 支付系统记录 |
| 用户留存 | >30% | 次日回访用户比例 |

### 数据监控工具建议
1. **Google Analytics**：免费，跟踪网站流量
2. **小红书后台**：自带数据分析
3. **自定义日志**：server.py已内置日志功能
4. **Excel/Google Sheet**：手动记录关键数据

## ⚠️ 常见问题解决

### Q1：工具访问很慢
- **原因**：免费托管资源限制
- **解决**：优化前端资源、启用缓存、考虑升级套餐

### Q2：OpenAI API调用失败
- **原因**：API Key错误或额度不足
- **解决**：
  1. 检查环境变量是否正确设置
  2. 登录OpenAI查看额度
  3. 备用方案：工具有本地知识库备用分析

### Q3：小红书链接被屏蔽
- **原因**：部分短链可能被屏蔽
- **解决**：
  1. 使用自定义域名
  2. 引导用户私信获取链接
  3. 使用小红书允许的链接平台

### Q4：用户反馈分析不准
- **原因**：AI模型限制或输入信息不足
- **解决**：
  1. 优化提示词（可修改server.py中的system_prompt）
  2. 收集更多用户反馈改进模型
  3. 明确告知用户这是辅助工具

## 🔄 后续优化

### 如果效果好（24小时数据达标）
1. **增加功能**：
   - 邮件订阅深度报告
   - 微信小程序版本
   - 多语言支持
2. **扩大推广**：
   - 知乎专栏持续输出
   - 微信公众号同步
   - 抖音短视频版本
3. **商业化**：
   - 增加企业版功能
   - 开发API服务
   - 建立付费社群

### 如果效果一般（24小时数据不达标）
1. **优化内容**：
   - A/B测试不同标题和封面
   - 调整发布时间
   - 优化工具用户体验
2. **调整策略**：
   - 聚焦某个细分领域（如只做外贸风险分析）
   - 降低付费门槛（如¥9.9 → ¥4.9）
   - 增加免费价值（如免费分析次数增加到10次）
3. **快速迭代**：
   - 收集用户反馈，48小时内发布优化版本
   - 尝试其他热点切入点

## 🎯 成功关键点

### 必须做到的3件事
1. **速度**：今天必须完成部署并开始发布
2. **测试**：部署后必须全面测试工具功能
3. **执行**：严格按照发布计划执行

### 可以灵活的3件事
1. **内容微调**：根据实时热点调整内容角度
2. **发布时间**：可根据用户活跃时间调整
3. **定价策略**：根据用户反馈调整付费门槛

### 绝对不能做的3件事
1. **等待完美**：不要等所有功能完美再发布
2. **忽视数据**：不要发布后不看数据
3. **违反平台规则**：不要使用违规手段推广

---

## 📞 紧急联系

如果部署或发布遇到问题：
1. **技术问题**：检查本指南的"常见问题解决"
2. **内容问题**：参考已有模板，保持核心价值不变
3. **策略问题**：基于数据快速调整，不要犹豫

**记住**：热点窗口期只有3-7天，第1天进场吃肉，第3天喝汤，第7天接盘。

**立即行动**：选择部署方案，现在开始！