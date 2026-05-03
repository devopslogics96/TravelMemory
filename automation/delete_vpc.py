import boto3
import sys

# Usage: python delete_vpc.py <vpc_id>

if len(sys.argv) != 2:
    print("Usage: python delete_vpc.py <vpc_id>")
    sys.exit(1)

vpc_id = sys.argv[1]

ec2 = boto3.client('ec2')

try:
    # Delete all dependencies first (subnets, IGWs, etc.) - Note: This is a simplified version
    # In practice, you need to delete associated resources manually or add more logic
    
    # Detach and delete IGW
    igws = ec2.describe_internet_gateways(Filters=[{'Name': 'attachment.vpc-id', 'Values': [vpc_id]}])
    for igw in igws['InternetGateways']:
        igw_id = igw['InternetGatewayId']
        ec2.detach_internet_gateway(InternetGatewayId=igw_id, VpcId=vpc_id)
        ec2.delete_internet_gateway(InternetGatewayId=igw_id)
    
    # Delete subnets
    subnets = ec2.describe_subnets(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])
    for subnet in subnets['Subnets']:
        ec2.delete_subnet(SubnetId=subnet['SubnetId'])
    
    # Delete route tables (except main)
    rts = ec2.describe_route_tables(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])
    for rt in rts['RouteTables']:
        if not rt.get('Associations') or not any(assoc.get('Main') for assoc in rt.get('Associations', [])):
            ec2.delete_route_table(RouteTableId=rt['RouteTableId'])
    
    # Delete security groups (except default)
    sgs = ec2.describe_security_groups(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])
    for sg in sgs['SecurityGroups']:
        if sg['GroupName'] != 'default':
            ec2.delete_security_group(GroupId=sg['GroupId'])
    
    # Finally delete VPC
    ec2.delete_vpc(VpcId=vpc_id)
    print(f"VPC {vpc_id} deleted successfully.")
except Exception as e:
    print(f"Error deleting VPC: {e}")
    print("Note: Ensure all dependent resources are deleted first.")