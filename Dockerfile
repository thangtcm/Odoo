# syntax=docker/dockerfile:1
FROM odoo:18.0

USER root

# Copy và cài đặt thư viện Python từ requirements.txt
COPY ./requirements.txt /tmp/requirements.txt
RUN pip3 install --no-cache-dir --break-system-packages -r /tmp/requirements.txt

# Copy thư mục custom_addons
COPY ./custom_addons /mnt/extra-addons

# Đặt quyền sở hữu
RUN chown -R odoo:odoo /mnt/extra-addons

RUN echo "[options]" >> /etc/odoo/odoo.conf && \
    echo "addons_path = /mnt/extra-addons,/usr/lib/python3/dist-packages/odoo/addons" >> /etc/odoo/odoo.conf

USER odoo

# Mở cổng Odoo
EXPOSE 8069

CMD ["odoo"]