output "service_url" {
  value       = google_cloud_run_v2_service.agent_service.uri
  description = "Public URL of the deployed Day Mapper AI Cloud Run service"
}

output "service_account_email" {
  value       = google_service_account.agent_sa.email
  description = "Email of the IAM Service Account assigned to the Cloud Run service"
}

output "telemetry_bucket_name" {
  value       = google_storage_bucket.telemetry_bucket.name
  description = "Cloud Storage bucket name for prompt-response completion logs and traces"
}

output "bigquery_analytics_dataset" {
  value       = google_bigquery_dataset.agent_analytics.dataset_id
  description = "BigQuery dataset ID for structured agent analytics"
}
