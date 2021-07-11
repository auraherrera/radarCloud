
# Welcome to RadarCloud!

This is an aws cdk python project built to demonstrate how I would attempt to deploy the resources of the assessment using insfrastructure as code.

## Architecture implementation

 * **Web** - includes an *Elastic Load Balancer* of type Application deployed on a public subnet receiving HTTP requests in port 80 and sending them to an *Autoscaling* group launching EC2 instances in a private subnet. Its security group allows access only from the load balancer security group in port 8080. The EC2 instances are running a simple httpd service configured through its userdata. The *Autoscaling* group has a desired capacity of 3 and the default configuration of one instance per availability zone. Additionally, this layer has access to an *S3* bucket intended for storing static content of the web app. This bucket policy has been blocked from public access and it has only allowed the instances role to access its metadata and objects.
 * **App** - includes two *Amazon ECS* clusters using Fargate capability. The difference between them is that the first one is to run simple tasks and the second one has an *Elastic Load Balancer* of type Network receiving TCP requests to allow the scaling of the service tasks. The tasks are running on private subnets and the task definition have container definitions pointing to private *ECR* repositories. The tasks will be logged in *CloudWatch* as their log driver was set to awslogs type.
 * **Data** - includes an RDS cluster of *Amazon Aurora* engine type. The instances are running in isolated subnets. The database admin password is stored in *Secrets Manager* and it's rotated every 30 days using a *Lambda* function.
## Considerations and assumptions
**Network configuration**

In order to set up and deploy all the required resources, it's needed to deploy a network layer that will create a VPC with 3 types of subnets: public, private and isolated. This VPC will have attached an internet gateway to allow access from the internet and each public subnets will have a nat gateway. The private subnets will have a route table with the nat gateway added.

**Database admin password rotation**

The component connecting to the database should have implemented a mechanism to retrieve the db password and manage the rotation happening every 30 days so it won't fail.

**Tags and backups**

The tagging approach is very simple in this implementation as it's only adding the tag with key environment to determine its type. In this case, it was set to *radarCloudTest*. This value will be relevant to the backups as the plan configured will backup every supported resources with this particular tag for demonstration purposes.

**Resource retention policies**

For this implementation, all the resources that are created with retain policy set by default to RETAIN have their values ovewritten for testing purposes so those can be destroyed when the CloudFormation stack are deleted. Depending on the design requirement, resources like the database, the ECR repositories and the backup vault can have this property setup explicitly back to retain.


## Possible improvements
* The S3 bucket can be set to encrypt its objects using KMS and the bucket policy can be even more restrictive. For this, the instance profile of the autoscaling group should have access to encrypt and decrypt its objects. Additionally, the KMS key can be either AWS managed or custom depending on the particular use case.
* 
