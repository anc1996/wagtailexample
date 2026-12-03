# wagtailexample 20.5 快速启动说明

> 更新日期：2026-12-02  
> 共用环境：`/root/anaconda3/envs/wagtail-latest`（`Python 3.13.18` + `Wagtail 8.1` + `Django 6.1.3` + `django-storages 1.14.6`）

- **同源目录**：`F:\openclaw\workspace\wagtail\wagtailexample`（`/mnt/f/openclaw/workspace/wagtail/wagtailexample`）
- **PostgreSQL 数据库**：`127.0.0.1:5432` / 库名 `wagtailexample`（配置见 `.env`）
- **RustFS 图片存储桶**：`http://192.168.20.5:9000/wagtailexample-media`
- **管理员账号**：`root` / `123456`

```bash
cd /mnt/f/openclaw/workspace/wagtail/wagtailexample
/root/anaconda3/envs/wagtail-latest/bin/python manage.py runserver 0.0.0.0:8054
```

- **后台常驻启动 / 查看日志 / 停止重启（日常维护速查）**：

```bash
# 后台启动（日志输出到 /tmp/wagtailexample_8054.log）
cd /mnt/f/openclaw/workspace/wagtail/wagtailexample
nohup /root/anaconda3/envs/wagtail-latest/bin/python manage.py runserver 0.0.0.0:8054 >/tmp/wagtailexample_8054.log 2>&1 &

# 查看进程与实时日志
ps -ef | grep "manage.py runserver 0.0.0.0:8054" | grep -v grep
tail -n 50 /tmp/wagtailexample_8054.log

# 停止服务
pkill -f "manage.py runserver 0.0.0.0:8054"
```

- 前台首页：`http://192.168.20.5:8054/`
- 后台地址：`http://192.168.20.5:8054/admin/`

详细信息与适配器细节请见 [README.md](./README.md) 与 [说明书/20.5迁移与PostgreSQL_RustFS适配说明.md](./说明书/20.5迁移与PostgreSQL_RustFS适配说明.md)。
