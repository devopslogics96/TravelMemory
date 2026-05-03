import boto3
import sys

# Usage: python create_security_group.py <group_name> <description> <vpc_id>

if len(sys.argv) != 4:
    print("Usage: python create_security_group.py <group_name> <description> <vpc_id>")
    sys.exit(1)

group_name = sys.argv[1]
description = sys.argv[2]
vpc_id = sys.argv[3]

ec2 = boto3.client('ec2')

try:
    response = ec2.create_security_group(
        GroupName=group_name,
        Description=description,
        VpcId=vpc_id
    )
    group_id = response['GroupId']
    print(f"Security group created successfully: {group_id}")
except Exception as e:
    print(f"Error creating security group: {e}")