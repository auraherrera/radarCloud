
# Welcome to RadarCloud!

This is an aws cdk python project built to demonstrate how I would attempt to deploy the resources of the assessment using insfrastructure as code.

  **Table of Contents**
  - [Architecture implementation](#architecture-implementation)
  - [AWS CDK application desing](#aws-cdk-application-desing)
  - [Considerations and assumptions](#considerations-and-assumptions)
  - [Disaster Recovery plan](#disaster-recovery-plan)
  - [Possible improvements and CDK limitations](#possible-improvements-and-cdk-limitations)

## Architecture implementation

 * **Web Tier** - includes an *Elastic Load Balancer* of type Application deployed on a public subnet receiving HTTP requests in port 80 and sending them to an *Autoscaling* group launching EC2 instances in a private subnet. Its security group allows access only from the load balancer security group in port 8080. The EC2 instances are running a simple httpd service configured through its userdata. The *Autoscaling* group has a desired capacity of 3 and the default configuration of one instance per availability zone. Additionally, this layer has access to an *S3* bucket intended for storing static content of the web app or objects produced in the app tier. This bucket policy has been blocked from public access and it has only allowed the instances role to access its metadata and objects.
 * **App Tier** - includes two *Amazon ECS* clusters using Fargate capability. The difference between them is that the first one is to run simple tasks for any type of batch processing to be pushed to an *S3* bucket and the second one has an *Elastic Load Balancer* of type Network receiving TCP requests to allow the scaling of the service tasks and to push data into the database. The tasks are running on private subnets and the task definition have container definitions pointing to private *ECR* repositories. The tasks will be logged in *CloudWatch* as their log driver was set to awslogs type.
 * **Data Tier** - includes an RDS cluster of *Amazon Aurora* engine type. The instances are running in isolated subnets. The database admin password is stored in *Secrets Manager* and it's rotated every 30 days using an *AWS Lambda* function.

## AWS CDK application desing

To make the application easy to deploy and update, the `app.py` deploys two stacks in Ireland region: 
* `RadarCloudNetworkStackEUW1` (of type `network_stack`) - This stack has the networking resources defined that later will be required for the rest of the other stacks resources. I decided to create `network_stack.py` decoupled from the rest of the stacks so this stack can deploy only the network resources that can be reused by other stacks deployed in the same account and region. If the design requires to have isolated VPCs then this `network_stack.py` can be added to `radar_cloud_stack.py`. 
* `RadarCloudStackEUW1` (of type `radar_cloud_stack`) - This stack is an instance of a "RadarCloud" for a specific account and region. It has nested stacks per tiers mentioned above (`web_stack`, `app_stack` and `data_stack`) with their resources definitions as well as the required stacks for dependent resources (for example, `ecr_stack`). I decided to split it this way as this design requires many resources to be deployed plus the resources required by the aws cdk, which means I could hit stack limits. Another advantage of this approach is that I could potentially replace a stack corresponding to an specific tier easily by pointing to a new file/stack.

Whenever it's required to deploy a 2nd iteration of this infrastructure in the same account and region using the same VPC, the `app.py` code can be modified to have a new stack of type `radar_cloud_stack`, for example `AnotherRadarCloudStackEUW1`, using the same vpc parameter.

On the other hand, if this same infrastructure has to be deployed in a different account and region, `app.py` can be modified to include a variable set with the account number and region required and new stacks of type `network_stack` and `radar_cloud_stack` can added (for example, `RadarCloudNetworkStackEUW2` and `RadarCloudStackEUW2` for London region).
## Considerations and assumptions
**Network configuration**

In order to set up and deploy all the required resources, it's needed to deploy a network layer that will create a VPC with 3 types of subnets: public, private and isolated. This VPC will have attached an internet gateway to allow access from the internet and each public subnets will have a nat gateway. The private subnets will have a route table with the nat gateway added.

**Database admin password rotation**

The component connecting to the database should have implemented a mechanism to retrieve the db password and manage the rotation happening every 30 days so it won't fail.

**Tags and backups**

The tagging approach is very simple in this implementation as it's only adding the tag with key environment to determine its type. In this case, it was set to `radarCloudTest`. This value will be relevant to the backups as the plan configured will backup every supported resource with this particular tag for demonstration purposes.

**Resource retention policies**

For this implementation, all the resources that are created with retain policy set by default to `RETAIN` have their values ovewritten for testing purposes so those can be destroyed when the CloudFormation stack are deleted. Depending on the design requirement, resources like the database, the ECR repositories and the backup vault can have this property setup explicitly back to retain.

## Disaster Recovery plan



## Possible improvements and CDK limitations

I know there must be a lot of ways to improve the implementation I'm presenting but I'm adding here the ones I could think of but, because of lack of time or cdk knowledge, I couldn't figure those out.

**Encryption**
* The S3 bucket can be set to encrypt its objects using KMS and the bucket policy can be even more restrictive. For this, the instance profile of the autoscaling group as well as the tasks running in the ECS scaled service should have access to encrypt and decrypt its objects. Additionally, the KMS key can be either AWS managed or custom depending on the particular use case.
* The backup vault can be created with an encryption key to protect the backupts.

**Dependencies**
* The images for the container definitions pushed to ECR could (or not) be deployed as part of the design although I was not able to do that so I created the repositories before deploying the infrastructure for testing purposes.

**Security**
* The connection between the app and data tiers were not configured as I would need more information about the requirements to handle the permissions. Potentially, the task definition of the ECS scaled service could have as environment variables the values of the database connection.
* Perhaps the backup vault can have a policy added to restrict access to the backups.

**Cost efficiency**
* The ECS clusters could also have added FARGATE_SPOT capability if the tasks in this desing can tolerate interruption. This will could improve its cost.

**Anticipating mistakes**
* The stacks can include termination protection to protect the stacks from being deleted by accident. This can be specially important for the `data_stack` and the `ecr_stack`.
* If there a requirement to use custom KMS and those are shared across services/resources, alarms in CloudWatch can be set up to notify if a key has been scheduled for deletion by mistake from events on CloudTrail.

**Monitoring**
* VPC Flow logs could be enabled if there's a requirement to analyze the network traffic.
* EC2 logs should be exported outside of the instances to a centralized place. It can be CloudWatch or any other agent like Prometheus using `node_exporter` as example.

**Tests and validation**
* To test the code, unit, integration, load or other tests can be implemented when pushing the code to the git repository (I haven't explored fully this using AWS CDK but it should be possible). However, a testing strategy has to be defined in terms of the resources to be deployed as well as post deployment tests, even if those are manual tests in Jira using Xray or similar.


