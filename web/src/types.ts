export type Line = {
  sku: string;
  catalog_key: string;
  description: string;
  qty: number;
  unit_price: number;
  amount: number;
  quote: string | null;
};

export type Draft = {
  report_id: string;
  branch: string;
  site_id: string;
  status: "urgent_impairment" | "ready_for_review" | "needs_customer_approval" | "no_billable_items";
  impairment: boolean;
  impairments: { system: string; quote: string }[];
  lines: Line[];
  not_quoted: { quote: string; reason: string }[];
  subtotal: number;
  discount_pct: number;
  discount: number;
  total: number;
  guard: { problems: string[]; ok: boolean };
  quote_id?: number;
};

export type Report = { report_id: string; branch: string; site_id: string; site_name: string; text: string };

export type Expected = { lines: Record<string, number>; impairment: boolean };

export type DemoData = {
  reports: Report[];
  drafts: Record<string, Record<string, Draft>>; // agent -> report_id -> draft
  expected: Record<string, Expected>;
  agents: { key: string; label: string }[];
};
