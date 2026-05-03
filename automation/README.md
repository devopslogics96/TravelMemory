# Automation Scripts for AWS EC2

This directory contains Python scripts using boto3 for automating EC2 operations.

## Prerequisites

- Install boto3: `pip install boto3`
- Configure AWS credentials (e.g., via AWS CLI or environment variables)
- Ensure your IAM user has necessary permissions for EC2 operations

## Scripts

### list_resources.py
Lists all EC2 instances and security groups.
Usage: `python list_resources.py`
Requires: `pip install tabulate`

### create_instance.py
Launches a new EC2 instance.
Usage: `python create_instance.py <ami_id> <instance_type> <key_name> <security_group_id> <subnet_id>`

### stop_instance.py
Stops a running EC2 instance.
Usage: `python stop_instance.py <instance_id>`

### delete_instance.py
Terminates an EC2 instance.
Usage: `python delete_instance.py <instance_id>`

### create_vpc.py
Creates a new network segment with DNS hostnames enabled.
Usage: `python create_vpc.py <cidr_block> <network_name>`

### delete_vpc.py
Deletes a network segment and attempts to clean up dependent resources.
Usage: `python delete_vpc.py <network_id>`
Note: Ensure all resources are deleted before running.

### create_security_group.py
Creates a new security group.
Usage: `python create_security_group.py <group_name> <description> <network_id>`

### update_security_group.py
Adds an ingress rule to an existing security group.
Usage: `python update_security_group.py <group_id> <protocol> <port> <cidr>`

### delete_security_group.py
Deletes an existing security group.
Usage: `python delete_security_group.py <group_id>`

## Notes


- Replace placeholders with actual values (e.g., AMI ID, network ID).
- These scripts assume basic configurations; customize as needed for your environment.
- Always test in a non-production environment first.