# 鎖定 Python 3.12 官方輕量版映像檔（Debian bookworm）
FROM python:3.12-slim-bookworm

# 不產生 .pyc，log 即時輸出
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# 安裝 git（開發時常用）
RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

# 建立非 root 使用者 vscode，讓容器內外檔案權限一致
ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=$USER_UID
RUN groupadd --gid $USER_GID $USERNAME \
    && useradd --uid $USER_UID --gid $USER_GID -m $USERNAME -s /bin/bash

# 以 root 身分安裝套件（build context 是專案根目錄，所以可以 COPY requirements.txt）
# 改了 requirements.txt 之後要「Rebuild Container」才會生效
COPY requirements.txt /tmp/requirements.txt
RUN pip install --upgrade pip \
    && pip install -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt

USER $USERNAME
