/**
 * Response expected from POST /api/v1/assistant/chat once the RAG is connected,
 * serialised to JSON without renaming or wrapping. One of:
 *  - RAGAssistant.ask() (models/RAG/rag/assistant.py), for questions that need evidence;
 *  - IntentAssistant.answer() (rag/intent_classification.py), for everything else.
 * Request body stays { question: string }.
 *
 * There is no status, refusal, score or language field. The router detects
 * en/fr/ar but does not return it.
 */

/** asdict(Chunk) — one retrieved passage. */
export type RagChunk = {
  chunk_id: string;
  file_path: string;
  category: string;
  line_start: number;
  line_end: number;
  /** Starts with "<file_path>:<line>\n". */
  text: string;
  document_id: string;
  document_name: string;
  reporting_years: number[];
  publication_year: number | null;
  entity: string;
  /** Always null today: the indexer does not read PDFs. */
  page_number: number | null;
  /** Absolute path on the server; not displayed. */
  source: string;
};

/** Numbered over the de-duplicated passages. The answer cites them as [C1], [C2]… */
export type RagReference = {
  number: number;
  chunk_id: string;
  document_name: string;
  file_path: string;
  line_start: number;
  line_end: number;
  reporting_years: number[];
  source: string;
};

export type RagQueryAnalysis = {
  years: number[];
  /** "YYYY-MM"; only filled for anomaly questions. */
  anomaly_dates: string[];
  anomaly_severity: '' | 'CONFIRMED' | 'STRONG' | 'MODERATE' | 'WEAK';
  anomaly_type: '' | 'consommation' | 'production';
  year_range: [number, number] | null;
  entities: string[];
  keywords: string[];
  intent: 'lookup' | 'comparison' | 'explanation' | 'how_to';
  categories: string[];
};

export type RagRetrieval = {
  embeddings_used: boolean;
  /** Set when vector search failed; may contain server details, so not displayed. */
  warning?: string | null;
  /** Present on direct answers: no search was run. */
  skipped?: boolean;
};

type RagCommon = {
  /** Markdown. */
  answer: string;
  categories: string[];
  sources: RagChunk[];
  model: string | null;
  query_analysis: RagQueryAnalysis;
  missing_years: number[];
  /** Integer keys become strings in JSON. */
  closest_available_years: Record<string, number | null>;
  retrieval: RagRetrieval;
  /** ask() itself omits it; the CLI adds "rag". */
  intent?: 'rag';
};

/** Normal answer. `answer` ends with an appended "References:" block when references exist. */
export type RagAnswer = RagCommon & {
  references: RagReference[];
  context_chunk_ids: string[];
};

/** No OpenRouter model available (includes a missing API key). */
export type RagModelUnavailable = RagCommon & {
  checkpoint: string;
};

/** Greeting, general energy question or off-topic request: no search, no citations. */
export type RagDirectAnswer = {
  answer: string;
  intent: 'general_conversation' | 'general_knowledge' | 'off_topic';
  /** null for off_topic (fixed reply). */
  model: string | null;
  sources: [];
  references: [];
  retrieval: RagRetrieval;
};

export type RagResponse = RagAnswer | RagModelUnavailable | RagDirectAnswer;
