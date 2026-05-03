import boto3
import sys

# Usage: python delete_instance.py <instance_id>

if len(sys.argv) != 2:
    print("Usage: python delete_instance.py <instance_id>")
    sys.exit(1)

instance_id = sys.argv[1]

ec2 = boto3.client('ec2')

try:
    ec2.terminate_instances(InstanceIds=[instance_id])
    print(f"Instance {instance_id} terminated successfully.")
except Exception as e:
    print(f"Error terminating instance: {e}")