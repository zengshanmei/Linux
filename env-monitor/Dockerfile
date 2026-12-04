# 环境监测平台 Dockerfile
# 基础镜像：官方 Python 3.11 精简版
FROM python:3.11-slim

# 容器内工作目录
WORKDIR /app

# 先复制依赖清单并安装（利用 Docker 层缓存，省构建时间）
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制应用源码
COPY app.py .

# 暴露 Flask 端口
EXPOSE 5000

# 数据库地址通过环境变量注入，默认指向宿主机的别名
ENV DB_HOST=host.docker.internal

# 启动命令（关闭 debug，生产模式）
CMD ["python", "app.py"]
