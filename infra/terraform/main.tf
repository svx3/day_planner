# Complete Production-Grade Infrastructure as Code (IaC) for Day Mapper AI

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# 1. Dedicated Service Account
resource "google_service_account" "agent_sa" {
  account_id   = "day-planner-sa"
  display_name = "Day Mapper AI Agent Service Account"
}

# 2. IAM Roles for Telemetry, Logging, Cloud Trace, and Vertex AI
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

resource "google_project_iam_member" "aiplatform_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.agent_sa.email}"
}

# 3. Cloud Storage Bucket for Telemetry & Completion Logs
resource "google_storage_bucket" "telemetry_bucket" {
  name                     = var.logs_bucket_name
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

resource "google_storage_bucket_iam_member" "bucket_writer" {
  bucket = google_storage_bucket.telemetry_bucket.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.agent_sa.email}"
}

# 4. BigQuery Dataset for Agent Analytics
resource "google_bigquery_dataset" "agent_analytics" {
  dataset_id                  = "day_planner_agent_analytics"
  friendly_name               = "Day Mapper AI Analytics"
  description                 = "Structured agent telemetry events, tool calls, and LLM completions."
  location                    = var.region
  default_table_expiration_ms = 2592000000 # 30 days
}

resource "google_bigquery_dataset_iam_member" "bq_editor" {
  dataset_id = google_bigquery_dataset.agent_analytics.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.agent_sa.email}"
}

# 5. Cloud Run v2 Service Definition
resource "google_cloud_run_v2_service" "agent_service" {
  name     = var.service_name
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    service_account = google_service_account.agent_sa.email

    containers {
      image = var.container_image

      resources {
        limits = {
          cpu    = "2000m"
          memory = "2Gi"
        }
      }

      env {
        name  = "GOOGLE_GENAI_USE_VERTEXAI"
        value = "true"
      }
      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "GOOGLE_CLOUD_LOCATION"
        value = var.region
      }
      env {
        name  = "LOGS_BUCKET_NAME"
        value = google_storage_bucket.telemetry_bucket.name
      }
      env {
        name  = "BQ_ANALYTICS_DATASET_ID"
        value = google_bigquery_dataset.agent_analytics.dataset_id
      }

      ports {
        container_port = 8000
      }
    }
  }
}

# 6. Allow Unauthenticated Public Access to Cloud Run Service
resource "google_cloud_run_v2_service_iam_member" "public_access" {
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.agent_service.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
