import { useEffect, useMemo, useState } from "react";
import type { DemoData, Draft, Expected, Report } from "./types";

const LIVE = new URLSearchParams(location.search).has("api");

const STATUS: Record<Draft["status"], string> = {
  urgent_impairment: "Impairment: call today",
  ready_for_review: "Ready for review",
  needs_customer_approval: "Needs customer PO",
  no_billable_items: "Nothing to bill",
};

const REASON: Record<string, string> = {
  recommendation: "Recommendation, not a deficiency",
  corrected_on_site: "Fixed on site at no charge",
  customer_action: "Owner action, not billable",
  covered_by_contract: "Covered by the site contract",
  needs_evaluation: "Needs evaluation before pricing",
  other: "Not billable",
};

const money = (n: number) => n.toLocaleString("en-US", { style: "currency", currency: "USD" });

type Span = { start: number; end: number; kind: "line" | "impair" | "skip"; key: string };

function findSpans(text: string, d: Draft | undefined): Span[] {
  if (!d) return [];
  const want: { q: string; kind: Span["kind"] }[] = [
    ...d.lines.filter((l) => l.quote).map((l) => ({ q: l.quote as string, kind: "line" as const })),
    ...d.impairments.map((i) => ({ q: i.quote, kind: "impair" as const })),
    ...d.not_quoted.map((n) => ({ q: n.quote, kind: "skip" as const })),
  ];
  const spans: Span[] = [];
  for (const w of want) {
    const at = text.indexOf(w.q);
    if (at < 0) continue;
    const s = { start: at, end: at + w.q.length, kind: w.kind, key: w.q };
    if (!spans.some((o) => s.start < o.end && o.start < s.end)) spans.push(s);
  }
  return spans.sort((a, b) => a.start - b.start);
}

function Marked({ text, spans, focus }: { text: string; spans: Span[]; focus: string | null }) {
  const out: JSX.Element[] = [];
  let i = 0;
  spans.forEach((s, n) => {
    if (s.start > i) out.push(<span key={`t${n}`}>{text.slice(i, s.start)}</span>);
    out.push(
      <mark key={`m${n}`} className={`hl ${s.kind} ${focus === s.key ? "focus" : ""}`}>
        {text.slice(s.start, s.end)}
      </mark>,
    );
    i = s.end;
  });
  out.push(<span key="end">{text.slice(i)}</span>);
  return <pre className="report">{out}</pre>;
}

function matchesKey(d: Draft | undefined, e: Expected | undefined): boolean | null {
  if (!d || !e) return null;
  const got: Record<string, number> = {};
  d.lines.filter((l) => l.catalog_key !== "trip").forEach((l) => (got[l.catalog_key] = (got[l.catalog_key] ?? 0) + l.qty));
  const same = Object.keys({ ...got, ...e.lines }).every((k) => got[k] === e.lines[k]);
  return same && d.impairment === e.impairment;
}

async function loadLive(): Promise<DemoData> {
  const rs: Omit<Report, "text" | "site_name">[] = await (await fetch("/api/reports")).json();
  const reports = await Promise.all(
    rs.map(async (r) => ({ ...r, site_name: r.site_id, text: (await (await fetch(`/api/reports/${r.report_id}`)).json()).text })),
  );
  return { reports, drafts: { auto: {} }, expected: {}, agents: [{ key: "auto", label: "Live" }] };
}

export default function App() {
  const [data, setData] = useState<DemoData | null>(null);
  const [agent, setAgent] = useState("claude");
  const [sel, setSel] = useState<string | null>(null);
  const [focus, setFocus] = useState<string | null>(null);
  const [decided, setDecided] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    (LIVE ? loadLive() : fetch("demo.json").then((r) => r.json())).then((d: DemoData) => {
      setData(d);
      setAgent(d.agents[0].key);
    });
  }, []);

  const drafts = data?.drafts[agent] ?? {};
  const queue = useMemo(() => {
    if (!data) return [];
    return [...data.reports].sort((a, b) => {
      const da = drafts[a.report_id], db = drafts[b.report_id];
      const ia = da?.impairment ? 1 : 0, ib = db?.impairment ? 1 : 0;
      if (ia !== ib) return ib - ia;
      return (db?.total ?? 0) - (da?.total ?? 0);
    });
  }, [data, drafts]);

  useEffect(() => {
    if (!sel && queue.length) setSel(queue[0].report_id);
  }, [queue, sel]);

  if (!data) return <div className="loading">Loading the review queue</div>;
  const report = data.reports.find((r) => r.report_id === sel);
  const d = sel ? drafts[sel] : undefined;
  const spans = report ? findSpans(report.text, d) : [];
  const key = sel ? matchesKey(d, data.expected[sel]) : null;

  async function draftLive() {
    if (!sel) return;
    setBusy(true);
    const res: Draft = await (await fetch(`/api/reports/${sel}/draft`, { method: "POST" })).json();
    setData({ ...data!, drafts: { ...data!.drafts, auto: { ...data!.drafts.auto, [sel]: res } } });
    setBusy(false);
  }

  async function decide(kind: "approved" | "sent back") {
    if (!sel || !d) return;
    if (LIVE && d.quote_id) {
      await fetch(`/api/quotes/${d.quote_id}/${kind === "approved" ? "approve" : "reject"}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ approver: "office" }),
      });
    }
    setDecided({ ...decided, [`${agent}:${sel}`]: kind });
  }

  const decision = sel ? decided[`${agent}:${sel}`] : undefined;

  return (
    <div className="app">
      <header className="bar">
        <h1>Quote review</h1>
        {data.agents.length > 1 && (
          <div className="seg" role="radiogroup" aria-label="Who drafted the quotes">
            {data.agents.map((a) => (
              <button key={a.key} role="radio" aria-checked={agent === a.key} className={agent === a.key ? "on" : ""} onClick={() => setAgent(a.key)}>
                {a.label}
              </button>
            ))}
          </div>
        )}
      </header>
      <div className="cols">
        <nav className="queue" aria-label="Review queue">
          {queue.map((r) => {
            const q = drafts[r.report_id];
            const ok = matchesKey(q, data.expected[r.report_id]);
            return (
              <button key={r.report_id} className={`qrow ${sel === r.report_id ? "sel" : ""}`} onClick={() => setSel(r.report_id)}>
                <span className="qid">{r.report_id}</span>
                <span className="qsite">{r.site_name}</span>
                <span className="qmeta">
                  {q ? <span className={`st ${q.status}`}>{STATUS[q.status]}</span> : <span className="st">Not drafted</span>}
                  {q && <span className="num">{money(q.total)}</span>}
                  {ok !== null && <span className={`key ${ok ? "yes" : "no"}`} title={ok ? "Matches the answer key" : "Differs from the answer key"}>{ok ? "matches key" : "off key"}</span>}
                </span>
              </button>
            );
          })}
        </nav>
        <section className="pane" aria-label="Inspection report">
          <div className="phead">
            <span className="mono">{report?.report_id}</span> <span>Branch {report?.branch}</span> <span>{report?.site_name}</span>
          </div>
          {report && <Marked text={report.text} spans={spans} focus={focus} />}
          <div className="legend">
            <span><mark className="hl line">quoted</mark></span>
            <span><mark className="hl impair">impairment</mark></span>
            <span><mark className="hl skip">not billed</mark></span>
          </div>
        </section>
        <section className="pane" aria-label="Draft quote">
          {!d && LIVE && (
            <button className="primary" disabled={busy} onClick={draftLive}>
              {busy ? "Drafting" : "Draft quote"}
            </button>
          )}
          {d && (
            <>
              <div className={`status ${d.status}`}>
                <strong>{STATUS[d.status]}</strong>
                {d.impairment && <span> The office calls the customer today; the quote follows.</span>}
                {d.status === "needs_customer_approval" && <span> The total is over this site's approval limit.</span>}
              </div>
              {d.impairments.map((i) => (
                <div key={i.quote} className="imp" onMouseEnter={() => setFocus(i.quote)} onMouseLeave={() => setFocus(null)}>
                  <span className="mono">{i.system.replace("_", " ")}</span> {i.quote}
                </div>
              ))}
              <table className="lines">
                <thead>
                  <tr>
                    <th>SKU</th>
                    <th>Item</th>
                    <th className="r">Qty</th>
                    <th className="r">Amount</th>
                  </tr>
                </thead>
                <tbody>
                  {d.lines.map((l, n) => (
                    <tr key={n} onMouseEnter={() => setFocus(l.quote)} onMouseLeave={() => setFocus(null)}>
                      <td className="mono">{l.sku}</td>
                      <td>
                        {l.description}
                        {l.quote && <div className="ev">“{l.quote}”</div>}
                        {!l.quote && <div className="ev">Added by the office system</div>}
                      </td>
                      <td className="r num">{l.qty}</td>
                      <td className="r num">{money(l.amount)}</td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr><td colSpan={3}>Subtotal</td><td className="r num">{money(d.subtotal)}</td></tr>
                  {d.discount > 0 && <tr><td colSpan={3}>Contract discount {d.discount_pct}%</td><td className="r num">-{money(d.discount)}</td></tr>}
                  <tr className="tot"><td colSpan={3}>Total</td><td className="r num">{money(d.total)}</td></tr>
                </tfoot>
              </table>
              {d.not_quoted.length > 0 && (
                <div className="skips">
                  <h2>Not billed</h2>
                  {d.not_quoted.map((n) => (
                    <div key={n.quote} className="skip" onMouseEnter={() => setFocus(n.quote)} onMouseLeave={() => setFocus(null)}>
                      <span className="mono">{REASON[n.reason] ?? n.reason}</span> {n.quote}
                    </div>
                  ))}
                </div>
              )}
              {d.guard.problems.length > 0 && (
                <div className="problems">
                  <h2>Guardrail notes</h2>
                  {d.guard.problems.map((p) => <div key={p}>{p}</div>)}
                </div>
              )}
              {key !== null && <p className={`keyline ${key ? "yes" : "no"}`}>{key ? "This draft matches the answer key." : "This draft differs from the answer key."}</p>}
              <div className="actions">
                {decision ? (
                  <span className="done">Quote {decision}{decision === "approved" ? ", work order opened" : ""}.</span>
                ) : (
                  <>
                    <button className="primary" disabled={d.status === "no_billable_items"} onClick={() => decide("approved")}>Approve and open work order</button>
                    <button onClick={() => decide("sent back")}>Send back</button>
                  </>
                )}
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
