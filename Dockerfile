FROM odoo:latest

USER root

# Cài đặt thư viện hệ thống (nếu cần)
RUN apt-get update && apt-get install -y \
    libpq-dev \
    build-essential \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Cài đặt thư viện Python từ requirements.txt (nếu có) hoặc danh sách cụ thể
COPY ./requirements.txt /tmp/requirements.txt
RUN pip3 install --no-cache-dir -r /tmp/requirements.txt

COPY ./custom_addons /mnt/extra-addons

RUN chown -R odoo:odoo /mnt/extra-addons

USER odoo

# Mở cổng Odoo
EXPOSE 8069

CMD ["odoo"]