
# Welcome to RadarCloud!

This is an AWS CDK python project built to demonstrate how I would attempt to deploy the resources of the assessment using insfrastructure as code.

  **Table of Contents**
  - [Architecture implementation](#architecture-implementation)
  - [AWS CDK application desing](#aws-cdk-application-desing)
    - [Commands to deploy the infrastructure](#commands-to-deploy-the-infrastructure)
  - [Considerations and assumptions](#considerations-and-assumptions)
  - [Disaster Recovery plan](#disaster-recovery-plan)
  - [Possible improvements](#possible-improvements)
  - [References and resources used in this project](#references-and-resources-used-in-this-project)



## Architecture implementation

 * **Web Tier** - includes an *Elastic Load Balancer* of type Application deployed on a public subnet receiving HTTP requests in port 80 and sending them to an *Autoscaling* group launching EC2 instances in a private subnet. Its security group allows access only from the load balancer security group in port 8080. The EC2 instances are running a simple httpd service configured through its userdata. The *Autoscaling* group has a desired capacity of 3 and the default configuration of one instance per availability zone. Additionally, this layer has access to an *S3* bucket intended for storing static content of the web app or objects produced in the app tier. This bucket policy has been blocked from public access and it has only allowed the instances role to access its metadata and objects.
 * **App Tier** - includes two *Amazon ECS* clusters using Fargate capability. The difference between them is that the first one is to run simple tasks for any type of batch processing to be pushed to an *S3* bucket and the second one has an *Elastic Load Balancer* of type Network receiving TCP requests to allow the scaling of the service tasks and to push data into the database. The tasks are running on private subnets and the task definition have container definitions pointing to private *ECR* repositories. The tasks will be logged in *CloudWatch* as their log driver was set to awslogs type.
 * **Data Tier** - includes an RDS cluster of *Amazon Aurora* engine type. The instances are running in isolated subnets and those are distributed on each availability zone with one write instance and two read replicas. The database admin password is stored in *Secrets Manager* and it's rotated every 30 days using an *AWS Lambda* function.

## AWS CDK application desing

To make the application easy to deploy and update, the `app.py` deploys two stacks in Ireland region: 
* `RadarCloudNetworkStackEUW1` (of type `network_stack`) - This stack has the networking resources defined that later will be required for the rest of the other stacks resources. I decided to create `network_stack.py` decoupled from the rest of the stacks so this stack can deploy only the network resources that can be reused by other stacks deployed in the same account and region. If the design requires to have isolated VPCs then this `network_stack.py` can be added to `radar_cloud_stack.py`. 
* `RadarCloudStackEUW1` (of type `radar_cloud_stack`) - This stack is an instance of a "RadarCloud" for a specific account and region. It has nested stacks per tiers mentioned above (`web_stack`, `app_stack` and `data_stack`) with their resources definitions as well as the required stacks for dependent resources (for example, `ecr_stack`). I decided to split it this way as this design requires many resources to be deployed plus the resources required by the aws cdk, which means I could hit stack limits. Another advantage of this approach is that I could potentially replace a stack corresponding to an specific tier easily by pointing to a new file/stack.

Whenever it's required to deploy a 2nd iteration of this infrastructure in the same account and region using the same VPC, the `app.py` code can be modified to have a new stack of type `radar_cloud_stack`, for example `AnotherRadarCloudStackEUW1`, using the same vpc parameter.

On the other hand, if this same infrastructure has to be deployed in a different account and region, `app.py` can be modified to include a variable set with the account number and region required and new stacks of type `network_stack` and `radar_cloud_stack` can added (for example, `RadarCloudNetworkStackEUW2` and `RadarCloudStackEUW2` for London region).

### Commands to deploy the infrastructure

*These were run on a MacOS having aws cdk (v1.112.0) and python (v3.9.6) installed. Additionally, docker (v20.10.7) must be running in order to push the docker assets to ECR.* 

1. Create the python environment and initialize the environment

    ``` $ virtualenv .venv ```

    ``` $ source .venv/bin/activate ```

2. Install the `requirements.txt`

    ``` $ python -m pip install -r requirements.txt ```

3. Create the cdk bootstrap

    ``` $ cdk bootstrap ```

4. Deploy all stacks 

    ``` $ cdk deploy --all ```

## Considerations and assumptions
**Network configuration**

In order to set up and deploy all the required resources, it's needed to deploy a network layer that will create a VPC with 3 types of subnets: public, private and isolated. This VPC will have attached an internet gateway to allow access from the internet and each public subnets will have a nat gateway. The private subnets will have a route table with the nat gateway added.

**Database admin password rotation**

The component connecting to the database should have implemented a mechanism to retrieve the db password and manage the rotation happening every 30 days so it won't fail.

**Tags and backups**

The tagging approach is very simple in this implementation as it's only adding the tag with key environment to determine its type. In this case, it was set to `radarCloudTest`. This value will be relevant to the backups as the plan configured will backup every supported resource with this particular tag for demonstration purposes.

**Resource retention policies**

For this implementation, all the resources that are created with retain policy set by default to `RETAIN` have their values ovewritten to `DESTROY` for testing purposes so those can be destroyed when the CloudFormation stack are deleted. Depending on the design requirement, resources like the database, the ECR repositories and the backup vault can have this property setup explicitly back to `RETAIN` or `SNAPSHOT`.

## Disaster Recovery plan

*As mentioned in the previous interview, I haven't had the chance to create a DR plan in the past, I have only implemented components of the plan designed by other. However, I have researched about it and I will add below the key components that I believe are relevant to this particular architecture design. I haven't assumed the recovery time objective nor the recovery point objective as this will be defined based on the use case by the business.*

I decided for this design to implement a strategy that will rely on backups and Aurora read replicas as well as to replicate not only the data but the resources in a secondary region (mult-region active/active). Depending on the finantial resources, the business and data regulatory requirements, the approach can be changed from multi-region to AZs within the same region.

* **About the RDS database**
    
    The `DB cluster` requires the backups to be configured based on the requirements. By default, the cluster has automated backups to be retained for 1 day. The preferred backup window is 30-minute at a random from an 8-hour block on a random day of the week. For this reason, it will be important to set up this settings explicitly in the resource to make those windows in a time that it can be predicted.

* **About the S3 bucket**

    The `S3 bucket` can be replicated to a secondary region. For this it will be required to create a IAM role in charge of the replication, a bucket created in this other region and an explicit statement on the bucket policy to allow access from this role in this other region. Additionally, if the bucket(s) is(are) encrypted, additional permissions should be added to the role and the bucket policy of the destination region to allow the decryption and re-encrytion of the objects when replicating them. 

* **About the code**

    My idea is to reuse the same code but include a DR flag on each of the stacks creation that will evaluate a condition on the creation of certain resources to determine whether those are a primary resource or a DR resource. This I will have to research well as some of the resources will require not the cdk but the Cfn* resource type when defining them (for example, the cluster read replica).

* **About other workload strategies**

    As mentioned above, the strategy that I chose was the multi-region that will allow to have a near zero downtime is the `multi-region active/active`. However, if downtime is ok within minutes/hours and a secondary region is not required, then `pilot light` (resources are switched off when not DR plus additional resources have to posibly be deployed) or `warm standby` (scaled-down but functional secondary infrastructure deployed) can be also considered and the same code can be reused.

## Possible improvements

*I know there must be a lot of ways to improve the implementation I'm presenting but I'm adding here the ones I could think of but, because of lack of time or cdk knowledge, I couldn't figure those out.*

**Encryption**
* The S3 bucket can be set to encrypt its objects using KMS and the bucket policy can be even more restrictive. For this, the instance profile of the autoscaling group as well as the tasks running in the ECS scaled service should have access to encrypt and decrypt its objects. Additionally, the KMS key can be either AWS managed or custom depending on the particular use case.
* The backup vault can be created with an encryption key to protect the backupts.
* The database cluster storage can be encrypted as well providing a master key.

**Dependencies**
* The images for the container definitions pushed to ECR could (or not) be deployed as part of the design although I was not able to push the docker assets to a custom repository, so I created the repositories as demostration but cdk will push the assets to the default aws-cdk/assets. Additionally, it would be better to pushed the images from a build (like in CodeBuild or Jenkins) instead of local to avoid issues regarding the CPU architectures (AMR based tasks are not supported and images created with this architecture failed on ECS Fargate - see https://github.com/aws/containers-roadmap/issues/793).

**Security**
* The connection between the app and data tiers were not configured as I would need more information about the requirements to handle the permissions. Potentially, the task definition of the ECS scaled service could have as environment variables the values of the database connection.
* Perhaps the backup vault can have a policy added to restrict access to the backups.

**Cost efficiency**
* The ECS clusters could also have added FARGATE_SPOT capability if the tasks in this desing can tolerate interruption. This will could improve its cost.

**Anticipating mistakes**
* The stacks can include termination protection to protect the stacks from being deleted by accident. This can be specially important for the `data_stack` and the `ecr_stack`.
* If there a requirement to use custom KMS and those are shared across services/resources, alarms in CloudWatch can be set up to notify if a key has been scheduled for deletion by mistake from events on CloudTrail.

**Monitoring and Logging**
* VPC Flow logs could be enabled if there's a requirement to analyze the network traffic.
* EC2 logs should be exported outside of the instances to a centralized place. It can be CloudWatch or any other agent like Prometheus using `node_exporter` as example.
* CloudWatch logs can be exported for the DB cluster.

**Tests and validation**
* To test the code, unit, integration, load or other tests can be implemented when pushing the code to the git repository (I haven't explored fully this using AWS CDK but it should be possible). However, a testing strategy has to be defined in terms of the resources to be deployed as well as post deployment tests, even if those are manual tests in Jira using Xray or similar.

**Additional services outside of the design to consider**
* Route53
* API gateway
* CloudFront
* CodePipeline
* CodeDeploy 
* CodeBuild

## References and resources used in this project

- [AWS CDK Python API reference](https://docs.aws.amazon.com/cdk/api/latest/python/modules.html)
- [Github aws/aws-cdk](https://github.com/aws/aws-cdk)
- [Github aws-samples/aws-cdk-examples](https://github.com/aws-samples/aws-cdk-examples)
- [Docker docs - Python/Build Images](https://docs.docker.com/language/python/build-images/)
- [AWS Reliability Pillar docs](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html)