-- One shared model for every acquired branch. Each branch keeps its own price book;
-- reports, quotes and work orders all point back to the branch and the site.

CREATE TABLE IF NOT EXISTS branches (
    code        text PRIMARY KEY,
    name        text NOT NULL,
    report_format text NOT NULL
);

CREATE TABLE IF NOT EXISTS price_book_items (
    branch      text NOT NULL REFERENCES branches(code),
    sku         text NOT NULL,
    catalog_key text NOT NULL,
    description text NOT NULL,
    unit        text NOT NULL,
    unit_price  numeric(10,2) NOT NULL CHECK (unit_price >= 0),
    PRIMARY KEY (branch, sku),
    UNIQUE (branch, catalog_key)
);

CREATE TABLE IF NOT EXISTS sites (
    site_id     text PRIMARY KEY,
    name        text NOT NULL,
    branch      text NOT NULL REFERENCES branches(code),
    covers_extinguisher_recharge boolean NOT NULL DEFAULT false,
    discount_pct numeric(5,2) NOT NULL DEFAULT 0,
    approval_over_usd numeric(10,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS inspection_reports (
    report_id   text PRIMARY KEY,
    site_id     text NOT NULL REFERENCES sites(site_id),
    branch      text NOT NULL REFERENCES branches(code),
    body        text NOT NULL,
    received_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS quotes (
    quote_id    bigserial PRIMARY KEY,
    report_id   text NOT NULL REFERENCES inspection_reports(report_id),
    status      text NOT NULL CHECK (status IN ('urgent_impairment','ready_for_review','needs_customer_approval',
                                                'no_billable_items','approved','rejected')),
    drafted_by  text NOT NULL,              -- 'claude', 'keyword', or a person
    subtotal    numeric(10,2) NOT NULL,
    discount    numeric(10,2) NOT NULL,
    total       numeric(10,2) NOT NULL,
    draft       jsonb NOT NULL,             -- the full guarded draft, for audit
    created_at  timestamptz NOT NULL DEFAULT now(),
    decided_by  text,
    decided_at  timestamptz
);

CREATE TABLE IF NOT EXISTS quote_lines (
    quote_id    bigint NOT NULL REFERENCES quotes(quote_id) ON DELETE CASCADE,
    line_no     int NOT NULL,
    branch      text NOT NULL,
    sku         text NOT NULL,
    qty         int NOT NULL CHECK (qty > 0),
    unit_price  numeric(10,2) NOT NULL,
    amount      numeric(10,2) NOT NULL,
    evidence    text,                        -- the report words that support the line
    PRIMARY KEY (quote_id, line_no),
    FOREIGN KEY (branch, sku) REFERENCES price_book_items(branch, sku)
);

CREATE TABLE IF NOT EXISTS impairments (
    quote_id    bigint NOT NULL REFERENCES quotes(quote_id) ON DELETE CASCADE,
    system      text NOT NULL,
    evidence    text NOT NULL,
    called_customer_at timestamptz
);

CREATE TABLE IF NOT EXISTS work_orders (
    work_order_id bigserial PRIMARY KEY,
    quote_id    bigint NOT NULL UNIQUE REFERENCES quotes(quote_id),
    site_id     text NOT NULL REFERENCES sites(site_id),
    status      text NOT NULL DEFAULT 'to_schedule',
    created_at  timestamptz NOT NULL DEFAULT now()
);
