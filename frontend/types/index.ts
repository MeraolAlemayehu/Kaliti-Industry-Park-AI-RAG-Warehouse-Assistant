export type Role = "admin" | "member";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: Role;
  organization_id: number | null;
  is_active: boolean;
  created_at: string;
}

export interface Organization {
  id: number;
  name: string;
  description: string;
  is_active: boolean;
  created_at: string;
}

export interface DocumentItem {
  id: number;
  title: string;
  description: string;
  category: string;
  visibility: "organization" | "shared";
  file_type: string;
  original_filename: string;
  size_bytes: number;
  status: "pending" | "processing" | "ready" | "failed";
  processing_error: string | null;
  version: number;
  organization_id: number | null;
  owner_id: number;
  created_at: string;
}

export interface Citation {
  label: string;
  document_id: number;
  chunk_id: number;
  title: string;
  excerpt: string;
  score: number;
}

export interface ChatResponse {
  conversation_id: number;
  answer: string;
  insufficient: boolean;
  citations: Citation[];
}

export interface Conversation {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface StoredMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  citations: Citation[] | null;
  created_at: string;
}

export interface Invitation {
  id: number;
  email: string;
  role: Role;
  organization_id: number | null;
  expires_at: string;
  accepted_at: string | null;
  created_at: string;
}

export interface Stats {
  total_users: number;
  total_organizations: number;
  total_documents: number;
  processed_documents: number;
  pending_documents: number;
  failed_documents: number;
  recent_documents: { id: number; title: string; status: string; created_at: string }[];
  recent_conversations: { id: number; title: string; updated_at: string }[];
}

export interface AuditEntry {
  id: number;
  actor_id: number | null;
  action: string;
  target_type: string | null;
  target_id: string | null;
  details: Record<string, unknown> | null;
  created_at: string;
}
