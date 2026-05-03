import boto3
import sys

# Usage: python create_instance.py <ami_id> <instance_type> <key_name> <security_group_id> <subnet_id>

if len(sys.argv) != 6:
    print("Usage: python create_instance.py <ami_id> <instance_type> <key_name> <security_group_id> <subnet_id>")
    sys.exit(1)

ami_id = sys.argv[1]
instance_type = sys.argv[2]
key_name = sys.argv[3]
security_group_id = sys.argv[4]
subnet_id = sys.argv[5]

ec2 = boto3.client('ec2')

try:
    response = ec2.run_instances(
        ImageId=ami_id,
        MinCount=1,
        MaxCount=1,
        InstanceType=instance_type,
        KeyName=key_name,
        SecurityGroupIds=[security_group_id],
        SubnetId=subnet_id
    )
    instance_id = response['Instances'][0]['InstanceId']
    print(f"Instance created successfully: {instance_id}")
except Exception as e:
    print(f"Error creating instance: {e}")