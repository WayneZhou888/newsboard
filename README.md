# 新闻看板 · 小白部署指南（约 15 分钟，免费，不用服务器）

原理：GitHub 每 30 分钟自动运行一次 fetch.py 抓新闻，结果存进 news.json；
网页（GitHub Pages）读取 news.json 显示。电脑和手机都能打开，你不用一直开着电脑。

## 第 1 步：注册 GitHub
打开 https://github.com → Sign up，用**个人邮箱**注册（不要用公司账号）。

## 第 2 步：新建仓库
右上角 “+” → New repository
- Repository name：newsboard
- 选 **Public**（免费账号的 Pages 需要公开仓库）
- 点 Create repository

## 第 3 步：上传文件
在新仓库页面点 “uploading an existing file”（或 Add file → Upload files），
把压缩包 newsboard_github 文件夹里的这 4 个文件（README.md 可选，上传后仓库首页会显示本指南）拖进去：
  index.html、fetch.py、config.py、news.json
页面最下方点 **Commit changes**。

## 第 4 步：创建自动更新任务（最关键）
仓库页面 → Add file → **Create new file**
- 文件名一栏输入：`.github/workflows/update.yml`（输入 / 时会自动变成文件夹）
- 用记事本打开压缩包里的 `.github/workflows/update.yml`，全选复制，粘贴到内容框
  （Mac 默认会隐藏 . 开头的文件夹，按 Command+Shift+. 可以显示出来）
- 点 Commit changes

## 第 5 步：允许自动任务写入
仓库顶部 **Settings** → 左侧 **Actions → General** → 页面最下方 Workflow permissions
→ 选 **Read and write permissions** → Save

## 第 6 步：开启网页
Settings → 左侧 **Pages** → Source 选 “Deploy from a branch”
→ Branch 选 **main**、文件夹选 **/(root)** → Save
等 1–2 分钟，页面顶部会显示网址：`https://你的用户名.github.io/newsboard/`

## 第 7 步：手动运行第一次
仓库顶部 **Actions** → 左侧 “更新新闻” → 右侧 **Run workflow** → 绿色按钮
等约 1 分钟出现绿色 ✓，打开第 6 步的网址就能看到新闻了。
之后每 30 分钟自动更新，网页每 5 分钟自动检查新数据，不用手动刷新。

## 手机使用
用手机浏览器打开网址 → 分享 → “添加到主屏幕”，用起来和 App 一样。

## 常见问题
| 现象 | 处理 |
|---|---|
| 页面显示“等待首次更新” | 做第 7 步 |
| Actions 出现红色 ✗ | 点进去看错误；多数是第 5 步没设置 |
| 页面提示“自动更新可能已停止” | Actions 页面看是否被暂停，点 Enable workflow |
| 想改关注的关键词 | 在 GitHub 上打开 config.py → 点铅笔图标编辑 → Commit |
| 国内打开慢 | github.io 在国内偶尔不稳定，换网络或稍后重试 |

注意：
- 免费 RSS 本身就有几分钟到几十分钟延迟；GitHub 定时任务高峰期也可能晚几分钟
- 仓库是公开的，不要上传任何公司内部数据
