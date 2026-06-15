# 使用官方轻量级 Python 镜像
FROM python:3.11-slim

# 设置容器内的工作目录
WORKDIR /app

# 设置环境变量，确保 Python 输出能够实时打印在终端上，且不生成 .pyc 字节码文件
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# 安装系统依赖（部分 Python 库编译时可能需要）
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8888
# 容器启动时默认执行的命令（保持容器运行，方便调试）
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--NotebookApp.token=''"]