import boto3
import sys

# Usage: python create_vpc.py <cidr_block> <vpc_name>

if len(sys.argv) != 3:
    print("Usage: python create_vpc.py <cidr_block> <vpc_name>")
    sys.exit(1)

cidr_block = sys.argv[1]
vpc_name = sys.argv[2]

ec2 = boto3.client('ec2')

try:
    response = ec2.create_vpc(CidrBlock=cidr_block)
    vpc_id = response['Vpc']['VpcId']
    
    # Add name tag
    ec2.create_tags(
        Resources=[vpc_id],
        Tags=[{'Key': 'Name', 'Value': vpc_name}]
    )
    
    # Enable DNS hostnames
    ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsHostnames={'Value': True})
    
    print(f"VPC created successfully: {vpc_id}")
except Exception as e:
    print(f"Error creating VPC: {e}")