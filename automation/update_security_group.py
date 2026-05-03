import boto3
import sys

# Usage: python update_security_group.py <group_id> <protocol> <port> <cidr>

if len(sys.argv) != 5:
    print("Usage: python update_security_group.py <group_id> <protocol> <port> <cidr>")
    sys.exit(1)

group_id = sys.argv[1]
protocol = sys.argv[2]
port = sys.argv[3]
cidr = sys.argv[4]

ec2 = boto3.client('ec2')

try:
    ec2.authorize_security_group_ingress(
        GroupId=group_id,
        IpPermissions=[
            {
                'IpProtocol': protocol,
                'FromPort': int(port),
                'ToPort': int(port),
                'IpRanges': [{'CidrIp': cidr}]
            }
        ]
    )
    print(f"Security group {group_id} updated successfully.")
except Exception as e:
    print(f"Error updating security group: {e}")