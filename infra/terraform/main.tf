# Terraform Infrastructure for Day Mapper AI Deployment on Google Cloud Run

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

variable "project_id" {
  type        = string
  description = "Google Cloud Project ID"
  default     = "retail-431118"
}

variable "region" {
  type        = string
  description = "Google Cloud Region"
  default     = "us-central1"
}

variable "service_name" {
  type        = string
  description = "Cloud Run Service Name"
  default     = "day-planner-agent"
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Cloud Storage Bucket for Completion Logs and Traces
resource "google_storage_bucket" "telemetry_bucket" {
  name                     = "${var.project_id}-day-planner-telemetry"
  location                 = var.region
  force_destroy            = true
  public_access_prevention = "enforced"

  uniform_bucket_level_access = true

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type = "Delete"
    }
  }
}

# Service Account for Day Mapper Agent
resource "google_service_account" "agent_sa" {
  account_id   = "day-planner-sa"
  display_name = "Day Mapper AI Agent Service Account"
}

# IAM Role Assignments for Telemetry & Cloud Trace
resource "google_project_iam_member" "trace_agent" {
  project = var.project_id
  role    = "roles/cloudtrace.agent"
  member  = "serviceAccount:${google_service_account.agent_sa.email}"
}

resource "google_project_iam_member" "log_writer" {
  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = "serviceAccount:${google_service_account.agent_sa.email}"
}

resource "google_storage_bucket_iam_member" "bucket_writer" {
  bucket = google_storage_bucket.telemetry_bucket.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.agent_sa.email}"
}

output "service_account_email" {
  value       = google_service_account.agent_sa.email
  description = "Service account email for deployment"
}

output "telemetry_bucket" {
  value       = google_storage_bucket.telemetry_bucket.name
  description = "Cloud Storage bucket for telemetry logs"
}
