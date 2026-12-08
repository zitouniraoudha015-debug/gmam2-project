import type { RagChunk, RagResponse } from './assistantTypes';

export type AnswerPart = { text: string; bold?: true } | { cite: number };
export type SourceView = {
  number: number;
  document: string;
  path: string;
  location: string;
  years: number[];
  excerpt: string;
  cited: boolean;
};
type Common = {
  sources: SourceView[];
  missingYears: { year: number; closest: number | null }[];
  /** Vector search failed, so only keyword search was used. */
  keywordOnly: boolean;
};
export type AssistantView =
  | { kind: 'not_connected' }
  // documents: searched the index; general: model knowledge; chat: greeting or off-topic.
  | (Common & { kind: 'answer'; basis: 'documents' | 'general' | 'chat'; parts: AnswerPart[] })
  | (Common & { kind: 'model_unavailable' });

/** Reads an indexed "key=value | key=value" row; null for any other text. */
export function rowFields(text: string): { label: string; value: string }[] | null {
  const pairs: [string, string][] = [];
  for (const segment of text.split(' | ')) {
    const match = /^([^=\s|][^=|\n]{0,40}?)=([\s\S]+)$/.exec(segment.trim());
    if (!match || match[1].endsWith(' ')) return null;
    pairs.push([match[1].toLowerCase(), match[2]]);
  }
  const unit = pairs.find(([key]) => key === 'unit');
  const joinUnit = unit && pairs.some(([key]) => key === 'value');
  const rank = (key: string) => (key === 'year' ? 0 : key === 'value' ? 1 : 2);
  return pairs
    .filter(([key]) => !(joinUnit && key === 'unit'))
    .sort((a, b) => rank(a[0]) - rank(b[0]))
    .map(([key, value]) => {
      const label = key.replace(/_/g, ' ');
      return {
        label: label.charAt(0).toUpperCase() + label.slice(1),
        value: joinUnit && key === 'value' ? `${value} ${unit[1]}` : value,
      };
    });
}

export function isRagResponse(value: unknown): value is RagResponse {
  const v = value as Record<string, unknown> | null;
  return !!v && typeof v.answer === 'string' && Array.isArray(v.sources)
    && (Array.isArray(v.references) || typeof v.checkpoint === 'string');
}

function source(chunk: RagChunk, number: number, cited: boolean): SourceView {
  const lines = chunk.line_start === chunk.line_end
    ? `line ${chunk.line_start}`
    : `lines ${chunk.line_start}-${chunk.line_end}`;
  const prefix = `${chunk.file_path}:${chunk.line_start}\n`;
  return {
    number,
    document: chunk.document_name || chunk.file_path,
    path: chunk.file_path,
    location: chunk.page_number != null ? `page ${chunk.page_number}` : lines,
    years: chunk.reporting_years,
    excerpt: chunk.text.startsWith(prefix) ? chunk.text.slice(prefix.length) : chunk.text,
    cited,
  };
}

function parseAnswer(answer: string, known: Set<number>): AnswerPart[] {
  const parts: AnswerPart[] = [];
  // Splitting on a capture group puts the citation markers at the odd positions.
  answer.split(/(\[C\d+(?:\s*,\s*C\d+)*\])/).forEach((piece, index) => {
    if (!piece) return;
    const numbers = index % 2 ? (piece.match(/\d+/g) ?? []).map(Number) : [];
    if (numbers.length && numbers.every((n) => known.has(n))) numbers.forEach((cite) => parts.push({ cite }));
    else parts.push({ text: piece });
  });
  return parts;
}

/** The two bits of Markdown that matter here; lists already read well as plain text. */
function applyMarkdown(parts: AnswerPart[]): AnswerPart[] {
  const markers = parts.reduce((n, p) => n + ('text' in p ? p.text.split('**').length - 1 : 0), 0);
  if (markers % 2) return parts;
  let bold = false;
  return parts.flatMap((part): AnswerPart[] => {
    if ('cite' in part) return [part];
    return part.text.split('**').flatMap((text, index): AnswerPart[] => {
      if (index > 0) bold = !bold;
      return text ? [bold ? { text, bold: true } : { text }] : [];
    });
  });
}

export function toView(response: unknown): AssistantView {
  if (!isRagResponse(response)) return { kind: 'not_connected' };

  const missingYears = 'missing_years' in response
    ? response.missing_years.map((year) => ({ year, closest: response.closest_available_years[String(year)] ?? null }))
    : [];
  const keywordOnly = !!response.retrieval?.warning;
  const basis = response.intent === 'general_knowledge' ? 'general'
    : response.intent === 'general_conversation' || response.intent === 'off_topic' ? 'chat'
      : 'documents';

  if (!('references' in response)) {
    return { kind: 'model_unavailable', missingYears, keywordOnly, sources: response.sources.map((c, i) => source(c, i + 1, false)) };
  }

  const { references } = response;
  // The generator appends its own reference list; the sources panel replaces it.
  const cut = references.length ? response.answer.lastIndexOf('\n\nReferences:\n[1] ') : -1;
  const body = (cut >= 0 ? response.answer.slice(0, cut) : response.answer)
    .replace(/^#{1,6}[ \t]+(.+)$/gm, '**$1**');
  const parts = applyMarkdown(parseAnswer(body, new Set(references.map((r) => r.number))));
  const cited = new Set(parts.flatMap((p) => ('cite' in p ? [p.cite] : [])));
  const chunks = new Map<string, RagChunk>((response.sources as RagChunk[]).map((c) => [c.chunk_id, c]));
  const sources = references.flatMap((r) => {
    const chunk = chunks.get(r.chunk_id);
    return chunk ? [source(chunk, r.number, cited.has(r.number))] : [];
  });

  return { kind: 'answer', basis, parts, sources, missingYears, keywordOnly };
}
