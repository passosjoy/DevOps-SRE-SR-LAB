terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Para estudo: use backend local. Em time real, prefira S3 + DynamoDB lock.
  # backend "s3" {
  #   bucket         = "my-tfstate-bucket"
  #   key            = "sre-lab/terraform.tfstate"
  #   region         = "us-east-1"
  #   dynamodb_table = "terraform-locks"
  #   encrypt        = true
  # }
}
