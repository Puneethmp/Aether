# ADR-001 — Studio vs. Aether OS

- **Status:** DECISION NEEDED (stub — do not implement Phase 1 until resolved)
- **Date raised:** 2026-06-10
- **Deciders:** Puneeth (sole operator)
- **Context docs:** [`FINAL_DECISION.md`](../../FINAL_DECISION.md) (Studio),
  [`PIVOT_TO_AETHER_OS.md`](../../PIVOT_TO_AETHER_OS.md) (Aether OS)

> This ADR exists because the code and the strategy have diverged. The repo
> builds a single-operator content pipeline (lantern + orchestrator), while
> `PIVOT_TO_AETHER_OS.md` (2026-05-13) proposes selling that pipeline to other
> creators as B2B SaaS. **Phase 0 is proven (see `MISSION_REPORT.md`); Phase 1
> cannot start until this is decided, because the two options diverge at the
> architecture layer.** This is the operator's call to make, not the engineer's.

## The decision

Which product does Phase 1 build on top of the proven Phase 0 pipeline?

### Option A — Aether Studio (original direction)

You are the creator. The pipeline produces *your* videos across the seven
verticals; you publish to your own channels. Revenue = ad/sponsor/views.

**Phase 1 architecture implications**
- Single tenant. No accounts, no auth surface, no billing.
- Build *toward publishing*: generation workers, editing service, publishing
  service, analytics ingestion, operator dashboard (the §10.1 services).
- The four approval gates are *your* gates; the dashboard is single-user.
- Cost model: you absorb every generation cost; cost-per-asset is the KPI.
- Success metric: published videos + retention/CTR on your channels.

**What code diverges toward A**
- No `users`/`tenants`/`subscriptions` tables; assets belong to the operator.
- Orchestrator stays single-tenant; no per-tenant queues or quotas.
- Publishing service holds *your* YouTube/IG/TikTok OAuth (one set of creds).
- Dashboard optimizes the 3-second single-operator review (CLAUDE.md §12).

### Option B — Aether OS (the pivot)

You are the toolmaker. The same pipeline becomes a hosted engine other creators
pay to use: concept in → publish-ready vertical video out. Revenue = B2B SaaS
($50–100/mo per customer; pass-through generation cost + margin).

**Phase 1 architecture implications**
- Multi-tenant from day one: accounts, auth, per-tenant isolation, billing.
- Build *toward an API + customer onboarding*, not toward your own channels.
- Customers bring (or fund) their own generation spend → cost becomes
  pass-through metering, not a margin threat. Per-tenant usage metering is core.
- The four gates become *the customer's* gates; publishing likely returns the
  asset to the customer rather than auto-posting (you may never hold their creds).
- Success metric: paying customers, retention, MRR — not your own views.

**What code diverges toward B**
- New foundational tables: `tenants`, `users`, `api_keys`, `subscriptions`,
  `usage_events`; every existing table gets a `tenant_id` and row-level scoping.
- Orchestrator FSM gains per-tenant queues, quotas, and backpressure isolation.
- Auth/billing surface (Stripe or similar) + a metering pipeline feeding invoices.
- A public, versioned, rate-limited **API** is the product surface; the dashboard
  becomes a customer console, not a single-operator panel.
- Publishing is mostly *deliver-back-to-customer*; less platform-OAuth code.

## Shared regardless of choice

The proven Phase 0 core is reusable either way: the asset state machine, the
lantern media pipeline (voice → captions → gate → assemble → exports), the
queue contracts, caching, and observability. **The divergence is the tenancy,
auth, billing, and publishing-vs-delivery layers** — which is exactly why this
must be decided before Phase 1, not retrofitted after.

## Risk the operator named

`PIVOT_TO_AETHER_OS.md` flags the real risk in its own §0: **four strategy
pivots in eight days, zero shipped artifacts.** Phase 0 now ships *something*
real (a proven pipeline). Whichever option is chosen, the binding constraint is
shipping a v0.1 to a real user (yourself for A, a paying creator for B) before
any further strategy change. The engineer's standing instruction from that doc:
refuse a fifth pivot before a v0.1 ships.

## Decision

**PENDING — Puneeth**

<!--
When deciding, record: the chosen option, the one-sentence why, and the date.
This unblocks Phase 1. Until then, no Phase 1 service (generation, editing,
publishing, analytics, dashboard, agents, tenancy, billing) should be built.
-->

## Consequences

- **Until decided:** Phase 1 is blocked. Keep the orchestrator dormant; keep
  lantern as the single proven artifact. Do not build speculative tenancy/billing
  *or* speculative publishing — they point opposite directions.
- **After A:** prioritize the publish-path services; stay single-tenant.
- **After B:** land the tenancy/auth/billing foundation *first*; it is far cheaper
  before the publish-path services exist than retrofitted afterward.
