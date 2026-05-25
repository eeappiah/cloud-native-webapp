# Cloud-Native-Webapp
Boba commodities - tech test

## DONE 
This is the list I was able to run and test:
    
    Python app/Webserver - DONE
    Dockerfile - DONE
    docker build works - DONE - Dockerfile is correct  
    docker run works - DONE - container runs correctly
    docker compose with MySQL  - DONE - full stack works end to end
    Terraform code - Done, but needs some testing with the actual AWS config
    Helm should work - not tested, but potentially be tested locally - possibly


# TO DO

## Infrastructure validation

If running this for real:

- Run `terraform apply` end-to-end against a real AWS account
- Move Terraform state to S3 for version locking. Or even have GitLab to help lock the Statefile
- Add Terragrunt to manage dev and prod environments without duplicating Terraform code

## Application

- Proper unit and integration tests. The CI pipeline runs `flake8`. Maybe add in SonarQube for unit tests
- Graceful shutdown handling so in-flight requests complete before Gunicorn workers terminate during rolling updates

## CI/CD and GitOps

- Set up an IAM role for GitHub Actions using OIDC and add the ECR push step to the pipeline. Currently, the CI builds the image but does not push it
- Install ArgoCD on the cluster and apply the Application manifest that watches `helm/webapp/values.yaml`
- Add the "GitOps redeploy" workflow that bumps the image tag in `values.yaml` on each merge to main
- Add `helm lint` and `helm template` checks to CI
- Image vulnerability scanning with Trivy as a CI gate. Figure out a way to limit pull requests and add a way to cache those images for scans

## Public Endpoint and SSL

- Register a real domain in Route53.
- Install `cert-manager` via Helm and configure a `ClusterIssuer` for Let's Encrypt
- Configure `external-dns` to manage Route53 records from Ingress annotations automatically
- Set the actual ACM certificate ARN in the Helm values once the cert is issued

## Monitoring and Logging

- Install `kube-prometheus-stack` via Helm. The Prometheus annotations are already on the deployment, but no Prometheus is running yet
- Build a Grafana dashboard for the webapp covering request rate, error rate, latency, and visit count

## Security

- Network policies restricting pod-to-pod communication. Currently, any pod can talk to any other.
- Deploy External Secrets Operator to sync secrets from Secrets Manager into Kubernetes Secrets.

