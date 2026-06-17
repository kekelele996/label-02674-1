# Excel Splitter - Docker Configuration
# Multi-stage build for ARM64/AMD64 compatibility

FROM python:3.11-slim AS base

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DISPLAY=:1 \
    LANG=zh_CN.UTF-8 \
    LC_ALL=zh_CN.UTF-8 \
    LANGUAGE=zh_CN:zh \
    VNC_RESOLUTION=1280x800 \
    VNC_COL_DEPTH=24

# Install system dependencies for GUI and VNC
RUN apt-get update && apt-get install -y --no-install-recommends \
    # X11 and GUI dependencies
    xvfb \
    x11vnc \
    fluxbox \
    # noVNC for browser access
    novnc \
    websockify \
    # Locale for UTF-8/CJK process environment
    locales \
    # Fonts for Chinese support
    fonts-wqy-zenhei \
    fonts-wqy-microhei \
    fonts-noto-cjk \
    # tkinter dependencies
    python3-tk \
    tk \
    # Utilities
    procps \
    supervisor \
    && sed -i 's/^# *zh_CN.UTF-8 UTF-8/zh_CN.UTF-8 UTF-8/' /etc/locale.gen \
    && locale-gen zh_CN.UTF-8 \
    && update-locale LANG=zh_CN.UTF-8 LC_ALL=zh_CN.UTF-8 LANGUAGE=zh_CN:zh \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY docker/startup.sh /startup.sh
RUN chmod +x /startup.sh

# Create necessary directories
RUN mkdir -p /app/testdata /root/.vnc

# Expose noVNC port
EXPOSE 6080

# Health check (using wget since curl is not installed)
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://localhost:6080/')" || exit 1

# Start services
CMD ["/startup.sh"]
