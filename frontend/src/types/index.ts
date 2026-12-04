export interface User {
  id: number;
  email: string;
  full_name: string;
  role: "Admin" | "Data Analyst" | "Reviewer" | "Read-only User";
  is_active: boolean;
}

export interface DashboardOverview {
  total_source_records: number;
  golden_records: number;
  total_transactions: number;
  duplicate_records: number;
  data_quality_score: number;
  pending_match_reviews: number;
}

export interface DashboardAnalytics {
  source_distribution: { name: string; count: number }[];
  product_distribution: { name: string; count: number }[];
  data_quality_issues: { name: string; count: number }[];
  monthly_transactions: { month: string; count: number; volume: number }[];
}

export interface CustomerSummary {
  id: number;
  golden_record_id: string;
  full_name: string;
  email: string | null;
  phone: string | null;
  status: string;
  source_systems: string[];
  product_count: number;
  created_at: string;
}

export interface SourceMapping {
  id: number;
  source_system: string;
  source_customer_id: string;
  match_confidence: string;
  created_at: string;
}

export interface BankingProduct {
  id: number;
  source_system: string;
  source_customer_id: string;
  product_type: string;
  product_name: string | null;
  product_identifier: string | null;
  amount: number | null;
  status: string;
  opened_date: string | null;
}

export interface TransactionItem {
  id: number;
  transaction_id: string;
  customer_id: number | null;
  source_customer_id: string;
  transaction_date: string;
  transaction_type: string;
  amount: number;
  merchant: string | null;
  status: string;
}

export interface AuditHistoryItem {
  id: number;
  customer_id: number;
  field_changed: string;
  previous_value: string | null;
  new_value: string | null;
  changed_by: string;
  reason: string | null;
  created_at: string;
}

export interface CustomerDetail {
  id: number;
  golden_record_id: string;
  full_name: string;
  email: string | null;
  phone: string | null;
  address: string | null;
  date_of_birth: string | null;
  status: string;
  survivorship_metadata: Record<string, string> | null;
  conflicting_values: Record<string, Record<string, string>> | null;
  created_at: string;
  updated_at: string;
  source_mappings: SourceMapping[];
  products: BankingProduct[];
  transactions: TransactionItem[];
  audit_history: AuditHistoryItem[];
}

export interface IngestionJob {
  id: number;
  filename: string;
  file_format: string;
  source_system: string;
  status: string;
  total_records: number;
  successful_records: number;
  failed_records: number;
  duplicate_records: number;
  created_at: string;
}

export interface MatchCandidateItem {
  id: number;
  record_a: {
    id: number;
    source_system: string;
    source_customer_id: string;
    full_name: string | null;
    email: string | null;
    phone: string | null;
    address: string | null;
  };
  record_b: {
    id: number;
    source_system: string;
    source_customer_id: string;
    full_name: string | null;
    email: string | null;
    phone: string | null;
    address: string | null;
  };
  exact_match_fields: string[];
  name_similarity: number;
  address_similarity: number;
  overall_score: number;
  classification: string;
  review_status: string;
  matching_attributes: string[];
  conflicting_attributes: string[];
}
