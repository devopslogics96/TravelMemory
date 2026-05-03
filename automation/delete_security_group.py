import boto3
import sys

# Usage: python delete_security_group.py <group_id>

if len(sys.argv) != 2:
    print("Usage: python delete_security_group.py <group_id>")
    sys.exit(1)

group_id = sys.argv[1]

ec2 = boto3.client('ec2')

try:
    ec2.delete_security_group(GroupId=group_id)
    print(f"Security group {group_id} deleted successfully.")
except Exception as e:
    print(f"Error deleting security group: {e}")