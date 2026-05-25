output "cluster_name" {
  value = module.cluster.cluster_name
}

output "ecr_repository_url" {
  value = module.cluster.ecr_repository_url
}

output "rds_endpoint" {
  value     = module.database.endpoint
  sensitive = true
}

output "configure_kubectl" {
  value = "aws eks update-kubeconfig --region ${var.aws_region} --name ${module.cluster.cluster_name}"
}