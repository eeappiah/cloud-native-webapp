# Cloud-Native-Webapp
Boba commodities - tech test

## DONE 
This is the list I was able to run and test:
    
    Python app/Webserver - DONE
    Dockerfile - DONE
    docker build works - DONE - Dockerfile is correct  
    docker run works              DONE - container runs correctly
    docker compose with MySQL     DONE - full stack works end to end
    Terraform code - Done but needs some testing with actual aws config
    Helm should work not tested but potential be tested locally - possibly

## TO DO

## Infrastructure validation

The Terraform configuration has been validated locally with:

    terraform init
    terraform validate    # passes
    terraform plan        # passes syntax and reference checks

I have not run `terraform apply` against a real AWS account.
The EKS control plane has no free tier and costs $0.10 per hour
just for existing. For this take-home test the configuration was
designed and validated but not applied.

If running this for real:

1. Create an S3 bucket for remote state
2. Uncomment the backend block in `terraform/main.tf`
3. Run `terraform init` to migrate state
4. Run `terraform apply -var="db_password=<secret>"`
5. Run `terraform destroy` immediately after testing


With more time notes - WIP