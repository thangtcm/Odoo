# syntax=docker/dockerfile:1
FROM odoo:18.0

USER root

# Cài đặt thư viện hệ thống với retry và fix lỗi repository
RUN apt-get clean && \
    rm -rf /var/lib/apt/lists/* && \
    echo "deb http://archive.ubuntu.com/ubuntu noble main restricted universe multiverse" > /etc/apt/sources.list && \
    echo "deb http://archive.ubuntu.com/ubuntu noble-updates main restricted universe multiverse" >> /etc/apt/sources.list && \
    echo "deb http://security.ubuntu.com/ubuntu noble-security main restricted universe multiverse" >> /etc/apt/sources.list && \
    apt-get update && \
    apt-get install -y \
    libxml2-dev \
    libxslt1-dev \
    libpq-dev \
    && apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Copy và cài đặt thư viện Python từ requirements.txt
COPY ./requirements.txt /tmp/requirements.txt
RUN pip3 install --no-cache-dir -r /tmp/requirements.txt

# Copy thư mục custom_addons
COPY ./custom_addons /mnt/extra-addons

# Đặt quyền sở hữu
RUN chown -R odoo:odoo /mnt/extra-addons

USER odoo

# Mở cổng Odoo
EXPOSE 8069

CMD ["odoo"]