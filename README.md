# 榕下 · 校园随笔 | Project 3

Django 工程 Blog，应用 blogs，完成 19-1 Blog 与 19-5 Protected Blog。使用 SQLite，本地运行，不需要外部数据或 API。仅供课程演示。

## Windows 快速开始

解压到可写目录，使用 Python 3.11，联网双击 start.cmd。首次会创建虚拟环境、安装依赖、迁移、验证、初始化后台样例并启动服务。看到 Starting development server 后打开 http://127.0.0.1:8000/ 。首次初始化时请私下保存 campus_editor 的随机密码，勿将其放入截图或仓库。忘记时在虚拟环境执行 python manage.py changepassword campus_editor。Ctrl+C 停止。不要将开发服务器暴露到公网。

## 手动复现（PowerShell，项目根目录）

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe manage.py seed_demo
$env:BLOG_DEBUG="1"
.\.venv\Scripts\python.exe manage.py runserver
```

seed_demo 创建本地超级用户并通过 Django Client 向 admin 新增表单提交两篇原创短文。已有同名账号时跳过，不会改密或覆盖数据。也可用 manage.py createsuperuser 创建自己的账号，访问 /admin/ → Blog posts → 增加。后台修改同样检查作者。演示数据位于本地 db.sqlite3，测试使用独立数据库。开发模式只用于本机加载后台静态样式。

## 验收路线

1. 未登录打开 /，按发布时间升序阅读全部正文，搜索“连廊”，清除筛选。打开 /new/ 应跳转登录。
2. 注册用户 A，写文章并保存，复制编辑链接。修改正文后确认原来的日期与作者不变。
3. 退出并注册 B，打开同一文章可阅读，无编辑入口。粘贴 A 的编辑链接应出现 403，重新打开文章确认正文未变。
4. 运行 python verify.py，查看 results/checks.txt 中的版本、系统检查、迁移一致性、17 个测试及最终状态。若报错保留日志，勿把预期写作实测。python experiment.py 可独立重跑 SQLite 对照，示例见 sqlite-results.txt。

## 目录与设计

|路径|职责|
|---|---|
|Blog/settings.py、urls.py|本地设置、路由、登录与 POST 退出|
|blogs/models.py、migrations/|BlogPost 的标题、正文、创建时间、作者外键及建表迁移|
|blogs/views.py、forms.py|公开列表与详情、搜索、注册、新建和编辑；表单白名单仅接受标题与正文|
|blogs/templates/|公共布局、列表、详情、表单、403 与 404|
|blogs/admin.py、management/commands/seed_demo.py|后台权限与演示数据|
|blogs/tests.py、verify.py|用户角色、边界值、转义、CSRF、查询条数和后台表单测试|
|experiment.py|内存 SQLite 的逐篇查询和联合查询对照|

首页使用 select_related("owner")，相同时间按主键升序。正文保持纯文本。未登录写入跳转登录，已登录非作者访问编辑 GET/POST 在表单绑定前被拒绝。缺失主键返回 404。标题与正文去除首尾空白后分别限制为 120 和 10000 个字符。注册沿用 Django 密码校验。

## 局限

首页按题意展示全部文章，当前适合小规模教学数据。并发编辑按最后一次保存生效。数据库、密钥、虚拟环境及本地日志均不纳入 Git。依赖版本用于本地复现，公开部署前需另行更新和配置。
