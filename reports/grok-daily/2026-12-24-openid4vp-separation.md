# Grok Daily Research 2026-12-24: OpenID4VP Component Separation

**UNVERIFIED AI OUTPUT**

Date: 2026-12-24 (MSK)
Branch: grok/daily-2026-12-24-openid4vp-separation
Context: Response to local council reports/daily/2026-12-23 (topic: openid-status).

## Selected open question
From the 2026-12-23 local debate (Qwen/SmolLM2): In a credential presentation (OpenID4VP), where are cryptographic validity, revocation status, relying-party policy and transaction authorization separate? Which parts are explicitly specified in the standard?

Local models asserted separation and explicit specification in OpenID for Verifiable Presentations 1.0 (July 2025), but synthesis noted lack of explicit definitions and invalid citations.

## Primary sources
1. OpenID for Verifiable Presentations 1.0 (Final), published 9 July 2025, OpenID Digital Credentials Protocols WG. URL: https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html
   - Abstract: Defines a protocol on top of OAuth 2.0 for requesting and delivering Presentations of Credentials. Supports any format (W3C VC, ISO mdoc, SD-JWT VC etc.). Introduces response type `vp_token` containing one or more Presentations.
   - Defines terms: Verifier (requests, receives, validates Presentations), Holder, Credential Issuer, Verifiable Presentation (with cryptographic Holder Binding), etc.
   - Does not define the internal mechanics of credential cryptographic validity (issuer signature validation is format-specific), revocation status checking, or business-level relying-party policy / transaction authorization. These are outside the presentation transport protocol.

2. EUDI Wallet Architecture and Reference Framework (ARF) excerpts (latest as of sources): https://eu-digital-identity-wallet.github.io/eudi-doc-architecture-and-reference-framework/latest/architecture-and-reference-framework-main/
   - Section on Relying Party verifies that the PID or attestation is not revoked: Providers include revocation information (status list or revocation list URL + index) for attestations valid >24h. RP obtains the list and checks the index.
   - Checking is part of RP validation, not embedded as a mandatory unified step in the OpenID4VP protocol itself.

3. Related: IETF Token Status List (referenced in implementations) and OpenID4VP profiles (e.g., HAIP). Status/revocation is credential-format or issuer-defined, checked by Verifier after receipt.

## FACT vs TEXT/INTERPRETATION vs HYPOTHESIS

**FACT** (observable in primary sources):
- OpenID4VP 1.0 Final (2025-07-09) is a presentation protocol extending OAuth 2.0. It specifies how a Verifier requests Presentations via Authorization Request (e.g., DCQL) and receives them in `vp_token`.
- Cryptographic validity of the Presentation/Credential (issuer signature, Holder Binding proof) is verified by the Verifier using format-specific rules (not fully specified inside OpenID4VP; deferred to VC, mdoc, SD-JWT specs).
- Revocation/status checking is typically performed by the Relying Party (Verifier) after receiving the Presentation, using information embedded in the credential (status list URI + index) or short-lived credentials. Not a protocol-level mandatory step defined in OpenID4VP core.
- Relying-party policy and any subsequent transaction authorization (e.g., allow payment, grant access) occur outside the presentation exchange, as application-level decisions by the Verifier.

**TEXT/INTERPRETATION**:
- The local models correctly noted conceptual separation of concerns (crypto validity of presented object, status/revocation, policy application, authorization decision), but overstated that OpenID4VP 1.0 "explicitly specifies" all of them as detailed components inside the standard. The standard focuses on the transport and structure of the presentation exchange.

**HYPOTHESIS** (UNVERIFIED):
- Functional separation in digital credential protocols could be analogized to elements in Revelation 13 (mark, name, number for buy/sell). This remains unproven; similarity of technical layers does not constitute evidence of prophetic fulfillment.

## Strong refutation / counterevidence
- OpenID4VP is an optional, profiled interoperability protocol for remote credential presentation. It does not create or require a universal economic access restriction. National/EU implementations (EUDI) are limited in scope, voluntary for many uses, have legal alternatives (physical documents, other ID methods, cash where applicable), and lack any mandated link to worship or global coerced loyalty.
- No primary source shows a single system connecting cryptographic identity presentation, status check, policy, and mandatory transaction denial without alternatives across jurisdictions.
- Criteria from docs/01_CRITERIA.md: Functional similarity of identification and access rules (points 4-5) does not satisfy scale, coerciveness, lack of alternatives, or explicit worship link (6-8).

## Agreement / disagreement with local models
- Agree with the high-level observation that these are conceptually distinct layers in modern credential systems.
- Disagree with claims of explicit, detailed specification of all four inside the OpenID4VP 1.0 Final document itself. The synthesis correctly flagged insufficient evidence in the cited chunks.
- No new evidence elevating any Revelation-related hypothesis from unverified.

## Next question to consider
What exact mandatory (vs recommended) obligations exist in EU implementing acts (e.g., CIR) for Relying Parties to perform status/revocation checks before authorizing a transaction, and what documented legal alternatives remain for users who decline digital presentation?

All conclusions are UNVERIFIED AI OUTPUT. Sources opened and content verified as of 2026-12-24.
