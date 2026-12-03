# Websites and web apps

## Scope

Proceed for the user's own site, an authorized test scope, public pages observed
passively, and interoperability documentation. Active probing, brute forcing,
fuzzing or injection against a production service needs written authorization.
Do not help reach accounts or data the user is not authorized to access, or
defeat authentication, paywalls or rate limits.

## Plan

Pick one primary question: surface (pages, routes, API origins, sockets,
third-party hosts), behavior (UI event to request to state), data (what is stored
locally), dependencies (frameworks, SDKs), change (between versions), or exposure
(what the shipped artifact declares).

## Steps

1. **Recognize the stack** from observed bundles and headers: React, Vue,
   Angular, Svelte, Next/Nuxt (hydration data), Remix, Astro, htmx, CMS output.
   Report the evidence, not the guess.
2. **Collect passively**: `list_browser_targets` for a page the user has open;
   `capture_browser_scenario` with declared actions when the agent must click or
   type. Pass the page origin and every API origin from the bundle in
   `allowed_origins`; read `completeness.excluded` before saying an API is absent.
3. **Shipped JavaScript**: `analyze_javascript_application` with
   `detail: "summary"`, then `trace_application_feature` once a seed (route,
   event, endpoint) is known. See `../core/javascript-applications.md`.
4. **Source maps**: if retained, use for original module names and say the map is
   declared by the site, not verified against the bundle.
5. **API surface**: endpoint table
   ([../../templates/endpoint-table.md](../../templates/endpoint-table.md)) from
   observed traffic and client-declared queries. Mark unobserved operations
   unknown. No introspection or enumeration against services you are not
   authorized to test.
6. **Realtime**: WebSocket, SSE, WebRTC data channels: endpoint, subprotocol,
   framing, message kinds. Raw bodies are omitted by default; use shape-only.
7. **Service workers and storage**: worker registration, cache names, manifest,
   IndexedDB and storage key names (values are not captured).
8. **WebAssembly**: `inspect_wasm_artifact`; imports, exports, custom sections;
   logic unknown without decompiled evidence.
9. **Third-party scripts**: hosts, apparent purpose, load order relative to
   consent. Describe; do not accuse. Continue in
   [../privacy/sdk-data-flow-audit.md](../privacy/sdk-data-flow-audit.md) for data flow.
10. **Auth flows**: shape only (cookie session, bearer, OAuth/OIDC redirect,
    passkey, CSRF header). Credential values are excluded from passive capture;
    do not extract, store or reuse tokens.
11. **Declared policies**: CSP, CORS, cookie flags, framing and referrer policy as
    observed declarations, not proof of vulnerability.

## Do not

- Claim a feature is absent because a bounded search missed it.
- Present reconstructed code as the vendor's source.
- Execute targets or run live probes beyond the declared request.
- Repeat secrets found in an artifact.

## Output

Stack evidence, an [endpoint table](../../templates/endpoint-table.md), declared policies, third-party inventory, and unknowns.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
