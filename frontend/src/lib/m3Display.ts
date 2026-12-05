// Display helpers of the M3 page (no React): indicator labels and themes, number formatting per unit,
// translation of the profile "highlight" lines, and the provenance line. Tested with `node --test`.

// ---------- the 38 indicators: readable label + theme ----------
export const THEMES = ['Economy', 'Electricity demand', 'Electricity mix', 'Emissions', 'Primary energy'] as const;
export type Theme = typeof THEMES[number];
export const INDICATORS: Record<string, { label: string; theme: Theme }> = {
  gdp_per_capita_constant_usd: { label: 'GDP per capita', theme: 'Economy' },
  gdp_growth: { label: 'GDP growth', theme: 'Economy' },
  industry_value_added_share_gdp: { label: 'Industry share of GDP', theme: 'Economy' },
  population: { label: 'Population', theme: 'Economy' },
  urban_population_share: { label: 'Urban population share', theme: 'Economy' },
  electricity_demand_twh: { label: 'Electricity demand', theme: 'Electricity demand' },
  electricity_demand_per_capita: { label: 'Electricity demand per capita', theme: 'Electricity demand' },
  electricity_demand_growth: { label: 'Electricity demand growth', theme: 'Electricity demand' },
  electricity_intensity_of_gdp: { label: 'Electricity intensity of GDP', theme: 'Electricity demand' },
  demand_gdp_elasticity_5y: { label: 'Demand–GDP elasticity (5-year)', theme: 'Electricity demand' },
  demand_growth_volatility_5y: { label: 'Demand growth volatility (5-year)', theme: 'Electricity demand' },
  net_electricity_imports_share_demand: { label: 'Net electricity imports (share of demand)', theme: 'Electricity demand' },
  net_electricity_imports_twh: { label: 'Net electricity imports', theme: 'Electricity demand' },
  transmission_distribution_losses_share: { label: 'Transmission and distribution losses', theme: 'Electricity demand' },
  electricity_generation_twh: { label: 'Electricity generation', theme: 'Electricity mix' },
  gas_share_electricity: { label: 'Gas share of electricity', theme: 'Electricity mix' },
  coal_share_electricity: { label: 'Coal share of electricity', theme: 'Electricity mix' },
  fossil_share_electricity: { label: 'Fossil share of electricity', theme: 'Electricity mix' },
  hydro_share_electricity: { label: 'Hydro share of electricity', theme: 'Electricity mix' },
  nuclear_share_electricity: { label: 'Nuclear share of electricity', theme: 'Electricity mix' },
  solar_share_electricity: { label: 'Solar share of electricity', theme: 'Electricity mix' },
  wind_share_electricity: { label: 'Wind share of electricity', theme: 'Electricity mix' },
  renewables_share_electricity: { label: 'Renewables share of electricity', theme: 'Electricity mix' },
  variable_renewables_share_electricity: { label: 'Variable renewables share of electricity', theme: 'Electricity mix' },
  low_carbon_share_electricity: { label: 'Low-carbon share of electricity', theme: 'Electricity mix' },
  renewables_generation_twh: { label: 'Renewables generation', theme: 'Electricity mix' },
  gas_generation_twh: { label: 'Gas-fired generation', theme: 'Electricity mix' },
  solar_capacity_gw: { label: 'Solar capacity', theme: 'Electricity mix' },
  wind_capacity_gw: { label: 'Wind capacity', theme: 'Electricity mix' },
  power_co2_intensity: { label: 'Power-sector CO₂ intensity', theme: 'Emissions' },
  power_co2_per_capita: { label: 'Power-sector CO₂ per capita', theme: 'Emissions' },
  power_sector_emissions_mtco2e: { label: 'Power-sector emissions', theme: 'Emissions' },
  primary_energy_twh: { label: 'Primary energy', theme: 'Primary energy' },
  primary_energy_per_capita: { label: 'Primary energy per capita', theme: 'Primary energy' },
  fossil_share_primary_energy: { label: 'Fossil share of primary energy', theme: 'Primary energy' },
  electricity_share_primary_energy: { label: 'Electricity share of primary energy', theme: 'Primary energy' },
  gas_consumption_twh: { label: 'Gas consumption', theme: 'Primary energy' },
  oil_consumption_twh: { label: 'Oil consumption', theme: 'Primary energy' },
};
const sentenceCase = (s: string) => s.replaceAll('_', ' ').replace(/^./, c => c.toUpperCase());
// Unknown keys never show raw codes with underscores: they fall back to a readable guess.
export const indicatorLabel = (key: string): string => INDICATORS[key]?.label ?? sentenceCase(key);
export const indicatorTheme = (key: string): Theme | 'Other' => INDICATORS[key]?.theme ?? 'Other';
export function indicatorsByTheme(keys: string[]): { theme: string; keys: string[] }[] {
  const groups = [...THEMES, 'Other' as const].map(theme => ({ theme: theme as string, keys: keys.filter(k => indicatorTheme(k) === theme).sort((a, b) => indicatorLabel(a).localeCompare(indicatorLabel(b))) }));
  return groups.filter(g => g.keys.length);
}

// ---------- number formats per unit ----------
// decimals: shares and growth rates 1, ratios and intensities 2, large quantities 0.
export const UNIT_FORMATS: Record<string, { decimals: number; suffix: string; name: string }> = {
  percent_of_generation: { decimals: 1, suffix: ' %', name: '% of generation' },
  percent_of_demand: { decimals: 1, suffix: ' %', name: '% of demand' },
  percent_of_primary_energy: { decimals: 1, suffix: ' %', name: '% of primary energy' },
  percent_of_GDP: { decimals: 1, suffix: ' %', name: '% of GDP' },
  percent_of_output: { decimals: 1, suffix: ' %', name: '% of output' },
  percent_of_population: { decimals: 1, suffix: ' %', name: '% of population' },
  percent_per_year: { decimals: 1, suffix: ' % per year', name: '% per year' },
  percentage_points: { decimals: 1, suffix: ' pp', name: 'percentage points' },
  ratio: { decimals: 2, suffix: '', name: 'ratio' },
  kWh_per_person: { decimals: 0, suffix: ' kWh per person', name: 'kWh per person' },
  kWh_per_constant_usd: { decimals: 2, suffix: ' kWh per constant USD', name: 'kWh per constant USD' },
  constant_USD: { decimals: 0, suffix: ' constant USD', name: 'constant USD' },
  gCO2_per_kWh: { decimals: 0, suffix: ' gCO₂/kWh', name: 'gCO₂ per kWh' },
  tCO2e_per_person: { decimals: 2, suffix: ' tCO₂e per person', name: 'tCO₂e per person' },
  MtCO2e: { decimals: 1, suffix: ' MtCO₂e', name: 'MtCO₂e' },
  TWh: { decimals: 1, suffix: ' TWh', name: 'TWh' },
  GW: { decimals: 1, suffix: ' GW', name: 'GW' },
  persons: { decimals: 0, suffix: ' persons', name: 'persons' },
};
export const unitDecimals = (unit: string | null | undefined) => UNIT_FORMATS[unit ?? '']?.decimals ?? 2;
export const unitName = (unit: string | null | undefined) => UNIT_FORMATS[unit ?? '']?.name ?? (unit ?? '').replaceAll('_', ' ');
export const formatNumber = (x: number, decimals: number) =>
  Number.isFinite(x) ? x.toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals }) : '—';
// "98.2 %", "9,440 kWh per person", "0.44 kWh per constant USD"
export const formatValue = (x: number, unit: string | null | undefined) =>
  Number.isFinite(x) ? `${formatNumber(x, unitDecimals(unit))}${UNIT_FORMATS[unit ?? '']?.suffix ?? (unit ? ` ${unitName(unit)}` : '')}` : '—';

// ---------- country profile: the "highlights" lines (French in the CSV) ----------
export const ordinal = (n: number) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? 'th' : ({ 1: 'st', 2: 'nd', 3: 'rd' } as Record<number, string>)[n % 10] ?? 'th'}`;
// "L'énergie primaire par habitant : la 2e plus faible des 14 pays (moyenne 2010-2024)" -> English, or null
// when the line does not have the expected shape or its indicator is unknown (the page then hides it).
export function translateHighlight(label: string | null | undefined, line: string | null | undefined, keyByFrenchLabel: Record<string, string>): string | null {
  const key = keyByFrenchLabel[(label ?? '').trim()];
  const m = /^.* : l[ae] (?:(\d+)(?:e|er|ère) )?plus (faible|élevée?) des (\d+) pays \(moyenne (\d{4})-(\d{4})\)$/.exec((line ?? '').trim());
  if (!key || !m) return null;
  const rank = m[1] ? Number(m[1]) : 1;
  const side = m[2] === 'faible' ? 'lowest' : 'highest';
  return `${indicatorLabel(key)}: ${rank === 1 ? `the ${side}` : `${ordinal(rank)} ${side}`} of ${m[3]} countries (${m[4]}–${m[5]} average)`;
}
export const ROLE_LABELS: Record<string, string> = { target: 'Target country', comparator: 'Comparison country' };

// ---------- provenance line ----------
export type Provenance = { run_id?: string; dataset_version?: string; model_version?: string; status?: string; run_status?: string };
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const longDate = (y: number, m: number, d: number) => `${d} ${MONTHS[m - 1]} ${y}`;
// Date of the results: the timestamp inside the run id when there is one (m3-20261203T193109Z-…),
// otherwise the date the results file was last written (`modified_utc`, from the API).
export function provenanceDate(run_id: string | undefined, modified_utc: string | undefined): string {
  const m = /(\d{4})(\d{2})(\d{2})T\d{6}Z/.exec(run_id ?? '');
  if (m) return longDate(Number(m[1]), Number(m[2]), Number(m[3]));
  const t = /^(\d{4})-(\d{2})-(\d{2})/.exec(modified_utc ?? '');
  return t ? longDate(Number(t[1]), Number(t[2]), Number(t[3])) : '';
}
export function provenanceLine(p: Provenance, modified_utc?: string): string {
  const date = provenanceDate(p.run_id, modified_utc);
  return `Source: M3 model${date ? ` · results of ${date}` : ''}`;
}
export function provenanceDetails(p: Provenance, file: string): string {
  return [file && `File: ${file}`, p.run_id && `Run: ${p.run_id}`, p.dataset_version && `Dataset: ${p.dataset_version}`,
    p.model_version && `Model: ${p.model_version}`, (p.status || p.run_status) && `Status: ${p.status || p.run_status}`].filter(Boolean).join('\n');
}
