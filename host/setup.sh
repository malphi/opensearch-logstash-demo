#!/bin/bash
# Runs on the Logstash host via SSM. Arg: OS_ENDPOINT
set -e
OS_ENDPOINT=$1
for i in $(seq 1 60); do [ -f /var/log/bootstrap-done ] && break; sleep 10; done
echo "OS_ENDPOINT=$OS_ENDPOINT" > /etc/sysconfig/logstash
mkdir -p /var/log/demo /opt/demo && chmod 755 /var/log/demo
cp /tmp/demo/gen_logs.py /tmp/demo/es-output-test.conf /opt/demo/
cp /tmp/demo/demo.conf /etc/logstash/conf.d/demo.conf
systemctl enable logstash
echo "== versions"; /usr/share/logstash/bin/logstash --version
/usr/share/logstash/bin/logstash-plugin list --verbose | grep -E 'opensearch|output-elasticsearch'
tail -3 /var/log/plugin-install.log
