# syntax=docker/dockerfile:1
FROM odoo:17.0

USER root

# Copy và cài đặt thư viện Python từ requirements.txt
COPY ./requirements.txt /tmp/requirements.txt
RUN pip3 install --no-cache-dir --break-system-packages -r /tmp/requirements.txt

# Copy thư mục custom_addons
COPY ./custom_addons /mnt/extra-addons

# Đặt quyền sở hữu
RUN chown -R odoo:odoo /mnt/extra-addons

USER odoo

# Mở cổng Odoo
EXPOSE 8069

CMD ["odoo"]