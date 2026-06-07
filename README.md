# AI 学习资料导航与学习规划工具

本项目仅用于学习资料导航、链接评分和学习方案生成。

## 项目说明

- 不提供盗版课程
- 不下载或搬运视频
- 不绕过平台限制
- 不抓取评论、弹幕等大量平台数据
- 所有视频和资料都跳回原平台查看
- 用户应自行核对官方政策信息

## 使用方式

1. 输入学习主题、关键词、省份、阶段、学习目标
2. 生成搜索入口
3. 用户自行打开搜索入口并粘贴候选链接
4. 系统判断链接类型并给出评分
5. 系统生成可复制给任意 AI 的学习方案提示词

## 部署说明

- 可部署到 Streamlit Community Cloud
- 仓库中只保留公开可上传的文件
- 不上传私人数据库、API Key、密码、`.env`、`secrets.toml`
- 不上传备份文件和缓存文件

## 允许上传的文件

- `app.py`
- `db.py`
- `requirements.txt`
- `README.md`
- `.gitignore`

## 本地启动

```powershell
cd "D:\编程cdo\编程\ai_learning_dashboard"
streamlit run app.py
```

