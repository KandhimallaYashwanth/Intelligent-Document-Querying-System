provider "aws" {
  region = "us-east-1"
}

# ----------------------------
#  VPC MODULE
# ----------------------------
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"

  name = "bedrock-poc-vpc"
  cidr = "10.0.0.0/16"

  azs             = ["us-east-1a", "us-east-1b"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]

  enable_nat_gateway = true
  single_nat_gateway = true

  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Terraform   = "true"
    Environment = "dev"
  }
}

# ----------------------------
# AURORA SERVERLESS MODULE
# ----------------------------
module "aurora_serverless" {
  source = "../modules/database"

  cluster_identifier = "my-aurora-serverless-${random_id.suffix.hex}"
  vpc_id             = module.vpc.vpc_id
  subnet_ids         = module.vpc.private_subnets

  database_name   = "myapp"
  master_username = "dbadmin"

  # Serverless v2 capacities
  max_capacity = 1
  min_capacity = 0.5   # Valid only inside Serverless V2 config

  allowed_cidr_blocks = ["10.0.0.0/16"]
}

# ----------------------------
# RANDOM SUFFIX FOR UNIQUE S3 BUCKET
# ----------------------------
resource "random_id" "suffix" {
  byte_length = 4
}

data "aws_caller_identity" "current" {}

locals {
  bucket_name = "bedrock-kb-${data.aws_caller_identity.current.account_id}-dev-${random_id.suffix.hex}"
}

# ----------------------------
# S3 BUCKET MODULE
# ----------------------------
module "s3_bucket" {
  source  = "terraform-aws-modules/s3-bucket/aws"
  version = "~> 3.0"

  bucket        = local.bucket_name
  acl           = "private"
  force_destroy = true

  control_object_ownership = true
  object_ownership         = "BucketOwnerPreferred"

  versioning = {
    enabled = true
  }

  server_side_encryption_configuration = {
    rule = {
      apply_server_side_encryption_by_default = {
        sse_algorithm = "AES256"
      }
    }
  }

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true

  tags = {
    Terraform   = "true"
    Environment = "dev"
  }
}
