# OpenSearch 3.7 + Logstash 8.7.0 Compatibility Demo (ruofeima-demo / 443920089082 / us-east-1)

CFN stack: `oslogstash-demo` (stack.yaml). Everything is inside VPC vpc-0c3cf6e4a0d170055; no public entry point.
- OpenSearch domain `oslogstash-demo`: OpenSearch_3.7, 1x t3.medium.search, VPC-only, FGAC (internal DB master user `admin`)
- Logstash host i-0d5630c2b25e4f48c: private subnet, no public IP, no SG inbound, reached via SSM; Logstash 8.7.0 rpm + logstash-output-opensearch 2.1.1
- Pipeline /etc/logstash/conf.d/demo.conf: file(nginx + JSON app) -> grok/date/useragent -> opensearch (aws_iam SigV4)
- FGAC: role logstash_writer <- backend role = EC2 HostRole ARN; internal user es_probe (only for the native ES output probe)

## Open tunnel + Dashboards
aws ssm start-session --profile ruofeima-demo --target i-0d5630c2b25e4f48c \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters host=vpc-oslogstash-demo-rdnf2rjuoe66nvb3kv5p6iihp4.us-east-1.es.amazonaws.com,portNumber=443,localPortNumber=9200
Browser: https://localhost:9200/_dashboards (accept the certificate warning). Username: admin.
Password: in Secrets Manager, arn:aws:secretsmanager:us-east-1:443920089082:secret:MasterSecret-oKllHzdasfcq-NRa2Yb

## Generate more logs (on the host, via SSM session)
sudo python3 /opt/demo/gen_logs.py 500 7   # append 500 nginx + 500 app lines; Logstash tails them automatically

## Tear down
aws cloudformation delete-stack --profile ruofeima-demo --stack-name oslogstash-demo

## OpenSearch MCP server (customer deliverable)
See `mcp-oneclick/`: CloudFormation template `opensearch-mcp-server.yaml`, guide `README.md`, Python example `examples/mcp_client.py`.
It targets public-endpoint domains only and is not deployed in this account.
