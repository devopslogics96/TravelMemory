import boto3
import sys

# Usage: python stop_instance.py <instance_id>

if len(sys.argv) != 2:
    print("Usage: python stop_instance.py <instance_id>")
    sys.exit(1)

instance_id = sys.argv[1]

ec2 = boto3.client('ec2')

try:
    response = ec2.stop_instances(InstanceIds=[instance_id])
    print(f"Instance {instance_id} stopped successfully.")
except Exception as e:
    print(f"Error stopping instance: {e}")