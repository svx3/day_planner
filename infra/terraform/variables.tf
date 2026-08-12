variable "project_id" {
  type        = string
  description = "Google Cloud Project ID"
  default     = "retail-431118"
}

variable "region" {
  type        = string
  description = "Google Cloud Deployment Region"
  default     = "us-central1"
}

variable "service_name" {
  type        = string
  description = "Cloud Run Service Name"
  default     = "day-planner-agent"
}

variable "container_image" {
  type        = string
  description = "Container image URI for Cloud Run deployment"
  default     = "us-central1-docker.pkg.dev/retail-431118/agent-repo/day-planner:latest"
}

variable "logs_bucket_name" {
  type        = string
  description = "Cloud Storage bucket name for completion logs and OTel traces"
  default     = "retail-431118-day-planner-telemetry"
}
