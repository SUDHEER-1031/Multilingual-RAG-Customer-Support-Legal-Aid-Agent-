export type SupportedLanguage = "en" | "hi" | "te";
export type ThemeMode = "light" | "dark" | "system";
export type UserRole = "user" | "admin";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  preferred_language: SupportedLanguage;
  preferred_theme: ThemeMode;
  tts_enabled: boolean;
  is_active: boolean;
  created_at: string;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Citation {
  id?: string;
  document_id: string | null;
  document_name: string;
  page_number: number;
  section_title?: string | null;
  excerpt: string;
  relevance_score: number;
  publication_date?: string | null;
  jurisdiction?: string | null;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  official_facts?: string | null;
  ai_explanation?: string | null;
  detected_language: SupportedLanguage;
  is_grounded: boolean;
  is_outdated_warning: boolean;
  disclaimer?: string | null;
  citations: Citation[];
  created_at: string;
}

export interface ConversationSummary {
  id: string;
  title: string;
  module: "chat" | "scheme" | "legal";
  language: SupportedLanguage;
  created_at: string;
  updated_at: string;
  message_count?: number;
}

export interface ConversationDetail extends ConversationSummary {
  messages: ChatMessage[];
}

export interface DocumentVersionInfo {
  id: string;
  version_number: number;
  file_name: string;
  page_count: number;
  chunk_count: number;
  status: string;
  error_message?: string | null;
  is_active: boolean;
  created_at: string;
}

export interface DocumentRecord {
  id: string;
  title: string;
  category: string;
  jurisdiction: string;
  language: string;
  publication_date?: string | null;
  official_url?: string | null;
  current_version: number;
  status: "pending" | "processing" | "indexed" | "failed";
  error_message?: string | null;
  created_at: string;
  updated_at: string;
  versions?: DocumentVersionInfo[];
}

export interface DocumentCategory {
  id: string;
  slug: string;
  display_name: string;
  description: string;
}

export interface EligibilityCriterion {
  key: string;
  question: string;
  question_hi?: string;
  question_te?: string;
  field_type: "boolean" | "number" | "select" | "text";
  options?: string[];
  expected_rule: string;
  required_value?: string | number | boolean;
  min_value?: number;
  max_value?: number;
  source_page?: number;
}

export interface SchemeRecord {
  id: string;
  document_id: string;
  document_title?: string;
  name: string;
  slug: string;
  category: string;
  jurisdiction: string;
  summary: string;
  benefits: string;
  eligibility_criteria: EligibilityCriterion[];
  required_documents: string[];
  application_steps: string[];
  official_url?: string | null;
  source_pages: number[];
  updated_at: string;
}

export interface EligibilityEvaluationResult {
  scheme_id: string;
  scheme_name: string;
  preliminary_match: boolean;
  matched_criteria: Array<{ key: string; label: string; status: "matched" | "unmatched" | "uncertain"; note: string }>;
  notice: string;
  source_pages: number[];
  document_id: string;
}

export interface HealthResponse {
  status: string;
  app_name: string;
  environment: string;
  database: { status: string; dialect: string };
  vector_store: { provider: string; mode: string; collection: string };
  ai: {
    openai_configured: boolean;
    chat_model: string;
    embedding_model: string;
    whisper_model: string;
  };
}
