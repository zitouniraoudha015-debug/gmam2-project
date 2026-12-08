// "latest" is avoided: the RAG router reads it as "test" and skips the data files.
const PROMPTS: Record<string, string[]> = {
  '/': ['Summarize Tunisia’s energy situation', 'How has electricity demand evolved?'],
  '/prediction-engine/forecast': ['Summarize the demand forecast', 'What drives electricity demand?', 'How does temperature affect demand?'],
  '/prediction-engine/anomalies': ['Which anomalies were detected?', 'What can explain a demand anomaly?'],
  '/prediction-engine/benchmark': ['Compare Tunisia and Morocco', 'Which countries are similar to Tunisia?', 'How does Tunisia’s renewable share compare?'],
  '/prediction-engine/optimization': ['Recommend an energy scenario', 'What limits renewable deployment?'],
  '/reports': ['What should an energy report include?', 'Summarize the key findings for a report'],
  '/data-results': ['Which energy data is available?', 'Which years does the data cover?'],
};

export function promptsFor(path: string): string[] {
  return PROMPTS[path.replace(/(.)\/+$/, '$1')] ?? PROMPTS['/'];
}
