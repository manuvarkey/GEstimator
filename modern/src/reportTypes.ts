export interface SignoffBlock {
  caption: string;
  body: string;
}
export interface EstimateFields {
  title: string;
  organization: string;
  reference: string;
  issue_date?: string;
  office: string;
  logo: string;
  signoff_intro: string;
  headings: Partial<Record<ReportSectionKind, string>>;
  notes: string;
  notes_format?: "html";
  facing_template?: string;
  facing_css?: string;
  signoff_blocks: SignoffBlock[];
}
/** Report inputs and authoritative snapshot values at the Python IPC boundary. */
export type ReportSectionKind =
  | "abstract"
  | "schedule"
  | "signoff"
  | "analyses"
  | "resources"
  | "resource_usage"
  | "measurement_abstract"
  | "measurements"
  | "narrative";
export type ReportColumnKey =
  | "category"
  | "amount"
  | "code"
  | "description"
  | "unit"
  | "quantity"
  | "rate"
  | "remarks"
  | "tax"
  | "discount"
  | "reference";
export interface ReportSection {
  id: string;
  kind: ReportSectionKind;
  title: string;
  enabled: boolean;
  body?: string;
  /** Non-narrative sections can carry the legacy wire marker "plain". */
  body_format?: "html" | "plain";
  columns?: ReportColumnKey[] | null;
  orientation?: "auto" | "portrait" | "landscape";
  new_page?: boolean;
  each_item_page?: boolean;
  show_name_of_work?: boolean;
  show_title?: boolean;
  signoff_blocks?: SignoffBlock[];
  signoff_intro?: string;
  description_lines?: number;
  description_words?: number;
  show_item_descriptions?: boolean;
}
export interface ReportSpecification {
  schema_version: 1;
  sections: ReportSection[];
  item_ids?: string[] | null;
  category_ids?: string[] | null;
  title: string;
  organization: string;
  reference: string;
  issue_date: string;
  office: string;
  logo: string;
  facing_template?: string;
  facing_css?: string;
  font_family?: string;
  font_scale?: number;
}
export type ReportFormat = "html" | "xlsx" | "pdf";
export interface ReportExportResult {
  saved: string;
  revision: number;
  warnings: string[];
}

/** Optional saved definition; unreadable future data remains intact until explicitly replaced. */
export interface ReportSettings {
  specification: ReportSpecification | null;
  defaults: ReportSpecification;
  warning: string;
  revision: number;
}

export interface ReportPdfPreview {
  kind: "pdf";
  pdf: string;
  total: string;
  destinations: { id: string; title: string }[];
  warnings: string[];
}

export type ReportPaginatedPreview = ReportPdfPreview | { kind: "html"; html: string; total: string; warning: string };
