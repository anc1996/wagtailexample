# wagtailexample 教学示例博客与作品集（Wagtail 8.1 + PostgreSQL 18 + RustFS 适配版）

## 项目概述

`wagtailexample`（包名 `wagtailblog`）是基于 **Wagtail 官方教程（Your First Wagtail Site + Portfolio 扩展教程）** 构建的学习型示例网站，代码内保留了完整的中文学习注释。主要功能模块包括：
- **门户首页**（`home`）：`HomePage` 展示 Hero 横幅图、简介文案、CTA 引导链接与富文本内容（`Tech Decode`）。
- **博客系统**（`blog`）：`BlogIndexPage`（文章索引）、`BlogPage`（含作者 `Author` 片段、多图画廊 `BlogPageGalleryImage`、标签 `ClusterTaggableManager`）、`BlogTagIndexPage`（按标签筛选文章）。
- **个人作品集**（`portfolio`）：`PortfolioPage` 使用自定义 `PortfolioStreamBlock`（`CardBlock`、`FeaturedPostsBlock`、`CaptionedImageBlock`、`HeadingBlock`、`EmbedBlock`）实现模块化排版。
- **通用站点组件与表单**（`base`、`search`）：包含全站社交导航设置（`NavigationSettings`）、可预览/草稿化的页脚片段（`FooterText`）、联系表单页（`FormPage`）及 PostgreSQL 全文站内搜索。

---

## 当前运行技术栈（2026-12 现代化基线）

| 组件 / 层级 | 技术选型与版本 | 说明 |
| :--- | :--- | :--- |
| **Python** | `3.13.18`（Conda `wagtail-latest`） | 复用 `20.5` 统一 Wagtail 共用环境 |
| **CMS / Web 框架** | `Wagtail 8.1` + `Django 6.1.3` | 已适配 Django 6.1 `MAILERS` 规范，零弃用警告 |
| **主数据库** | `PostgreSQL 18.7` + `psycopg[binary] 3.3.9` | 独立库 **`wagtailexample`**，已启用 `django.contrib.postgres` 全文检索 |
| **图片与媒体存储** | `RustFS 1.0.4`（S3 兼容）+ `django-storages 1.14.6` + `boto3 1.44.17` | 独立存储桶 **`wagtailexample-media`**，自动生成并托管 Wagtail 图片裁切缩略图 |
| **静态资源** | `ManifestStaticFilesStorage` | 已收集 `215` 个静态文件至 `static/` |
| **环境配置** | `python-dotenv 1.2.4` + `dj-database-url 3.1.2` | `manage.py` 与 `wsgi.py` 自动加载根目录 `.env` |

---

## 快速开始（`192.168.20.5` WSL2 同源环境）

本项目采用 Windows 与 WSL2 同源目录开发运行：
- Windows 路径：`F:\openclaw\workspace\wagtail\wagtailexample`
- WSL2 路径：`/mnt/f/openclaw/workspace/wagtail/wagtailexample`

### 1. 环境变量说明

PostgreSQL 与 RustFS 连接信息保存在根目录 `.env`（已被 `.gitignore` 忽略，不提交至 Git）。如需在新环境重新部署，可复制模板并填写真实凭据：

```bash
cp .env.example .env
```

### 2. 系统自检

```bash
cd /mnt/f/openclaw/workspace/wagtail/wagtailexample
PY=/root/anaconda3/envs/wagtail-latest/bin/python

# 零警告系统检查与迁移检查
$PY -Wd manage.py check
$PY -Wd manage.py makemigrations --check --dry-run
```

### 3. 启动开发/演示服务

同工作区 `bakerydemo` 使用 `8052`、`NewsTemplate` 使用 `8053`，本项目建议使用 `8054` 端口启动：

```bash
cd /mnt/f/openclaw/workspace/wagtail/wagtailexample
/root/anaconda3/envs/wagtail-latest/bin/python manage.py runserver 0.0.0.0:8054
```

如需后台常驻运行、查看日志或停止服务：

```bash
# 后台常驻启动
cd /mnt/f/openclaw/workspace/wagtail/wagtailexample
nohup /root/anaconda3/envs/wagtail-latest/bin/python manage.py runserver 0.0.0.0:8054 >/tmp/wagtailexample_8054.log 2>&1 &

# 查看进程与日志
ps -ef | grep "manage.py runserver 0.0.0.0:8054" | grep -v grep
tail -n 50 /tmp/wagtailexample_8054.log

# 停止服务
pkill -f "manage.py runserver 0.0.0.0:8054"
```

---

## 核心路由与管理员账号

### 常用访问入口（以端口 `8054` 为例）

- **前台首页（Tech Decode）**：`http://192.168.20.5:8054/`
- **音乐博客列表**：`http://192.168.20.5:8054/音乐/`（及 `/music/`）
- **示例文章**：`http://192.168.20.5:8054/音乐/和声/`、`/音乐/旋律/`、`/音乐/节奏/`
- **作品集页面**：`http://192.168.20.5:8054/wagtail-developer/`
- **联系表单页**：`http://192.168.20.5:8054/blog精彩内容/`
- **站内搜索**：`http://192.168.20.5:8054/search/?query=和声`
- **Wagtail 后台管理**：`http://192.168.20.5:8054/admin/`
- **Django Admin 后台**：`http://192.168.20.5:8054/django-admin/`
- **RustFS 控制台**：`http://192.168.20.5:9001/`（存储桶 `wagtailexample-media`）

### 管理员账号信息（仅限内网调试使用）

| 账号用途 | 用户名 | 密码 | 权限 |
| :--- | :--- | :--- | :--- |
| **后台超级管理员** | `root` | `123456` | 超级管理员（Superuser） |

---

## 模块与说明书索引

### 业务子应用
- `home`（首页模型）、`blog`（博客列表、文章、作者画廊与标签筛选）、`portfolio`（作品集 StreamField 与卡片/精选文章块）、`base`（全局导航、页脚片段与联系表单）、`search`（全文搜索视图）、`wagtailblog`（项目配置与全局模板）。

### 前端设计系统与静态资源（深林雅集 · Botanical Forest Atelier）
- **零构建依赖**：全部视觉样式与交互直接位于 `wagtailblog/static/css/wagtailblog.css` 与 `wagtailblog/static/js/wagtailblog.js`，无 Node/Vite 打包依赖，系统与中文字体栈开箱即用。
- **明暗双主题**：通过 CSS 变量（`:root` 与 `[data-theme="dark"]`）实现矿物雾白/静谧深林双主题，支持顶栏手动切换并持久化至 `localStorage`，首屏内联脚本防闪烁，且延续 `<meta name="color-scheme" content="light dark">` 与系统偏好回退。
- **全站组件与交互**：
  - 单行吸顶毛玻璃导航栏、移动端抽屉菜单、保留 `.skip-link` 跳至主内容与右下角 `{% wagtailuserbar "bottom-right" %}`；
  - 首页居中 Hero 舞台与卡片化长文阅读区；
  - 博客列表 3 列响应式封面卡片网格（无图文章提供几何植物 SVG 占位保持视觉对齐）；
  - 文章详情页支持圆形作者头像、画廊 2 列网格与键盘可控灯箱预览（`ESC` / 左右键）、交互式标签胶囊（无 `tags` 页时自动回退至站内搜索）；
  - 作品集 StreamField / `CardBlock` / `FeaturedPostsBlock`、联系表单渐进式客户端校验与感谢页、站内搜索中文路径解码及 `404` / `500` 页面完整统一。
- **静态文件更新**：修改 `wagtailblog/static/` 后需执行 `/root/anaconda3/envs/wagtail-latest/bin/python manage.py collectstatic --noinput` 同步至 `static/`（`ManifestStaticFilesStorage`）。

### 运维与适配说明书
- [20.5 迁移与 PostgreSQL / RustFS 适配说明](./说明书/20.5迁移与PostgreSQL_RustFS适配说明.md)
- [20.5 快速启动说明（STARTUP_20.5.md）](./STARTUP_20.5.md)
