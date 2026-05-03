import boto3
from tabulate import tabulate

# Install tabulate if not present: pip install tabulate

ec2 = boto3.client('ec2')

def list_instances():
    try:
        response = ec2.describe_instances()
        instances = []
        for reservation in response['Reservations']:
            for instance in reservation['Instances']:
                instances.append({
                    'Instance ID': instance['InstanceId'],
                    'State': instance['State']['Name'],
                    'Instance Type': instance['InstanceType'],
                    'Public IP': instance.get('PublicIpAddress', 'N/A'),
                    'Private IP': instance.get('PrivateIpAddress', 'N/A')
                })
        print("EC2 Instances:")
        print(tabulate(instances, headers='keys', tablefmt='grid'))
    except Exception as e:
        print(f"Error listing instances: {e}")

def list_security_groups():
    try:
        response = ec2.describe_security_groups()
        sgs = []
        for sg in response['SecurityGroups']:
            sgs.append({
                'Group ID': sg['GroupId'],
                'Group Name': sg['GroupName'],
                'Description': sg['Description'],
                'VPC ID': sg.get('VpcId', 'N/A')
            })
        print("\nSecurity Groups:")
        print(tabulate(sgs, headers='keys', tablefmt='grid'))
    except Exception as e:
        print(f"Error listing security groups: {e}")

if __name__ == "__main__":
    list_instances()
    list_security_groups()