export const assistantQuestions = {
  production: 'How much electricity did Tunisia generate in 2022? Give the value and unit.',
  anomaly: 'What severity and evidence level does the M2 report give for PROD-2022-06?',
  comparison: 'Compare Tunisia and Morocco’s electricity demand per person in 2022.',
  solar: 'How do solar panels turn sunlight into electricity?',
};

const PROMPTS: Record<string, string[]> = {
  '/': [assistantQuestions.production, assistantQuestions.solar],
  '/prediction-engine/forecast': [
    'What was Tunisia’s electricity demand in 2022?',
    'How can hot weather affect electricity demand?',
  ],
  '/prediction-engine/anomalies': [
    assistantQuestions.anomaly,
    'What period and anomalous months does the M2 report identify for CONS-2022-06?',
  ],
  '/prediction-engine/benchmark': [
    assistantQuestions.comparison,
    'Compare total electricity demand in Tunisia and Morocco in 2022.',
  ],
  '/prediction-engine/optimization': [
    'How can battery storage help integrate solar and wind power?',
    'What is a capacity factor, and why does it matter for energy planning?',
  ],
  '/reports': [
    'Summarize the evidence the M2 report lists for CONS-2019-10.',
    'According to the indexed energy data, what was Tunisia’s electricity demand per person in 2022?',
  ],
  '/data-results': [
    'What was Tunisia’s total electricity demand in 2022? Cite the data source.',
    'What is the difference between kW and kWh?',
  ],
};

export function promptsFor(path: string): string[] {
  return PROMPTS[path.replace(/(.)\/+$/, '$1')] ?? PROMPTS['/'];
}
