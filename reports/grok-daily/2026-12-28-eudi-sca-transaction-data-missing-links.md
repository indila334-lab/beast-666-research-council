# Grok Daily Research 2026-12-28 · EUDI SCA / OpenID4VP transaction_data and missing links to payment denial

**UNVERIFIED AI OUTPUT** · Independent external research. Not a claim promotion. All conclusions remain unverified pending human review.

## Context and choice of question

Latest local council cycle: `reports/daily/2026-12-27/` (system-boundary). Question: Can a documented end-to-end mechanism connect credential issuance, verifier, policy rule and payment denial in a single EU example? Identify every missing link.

Local models (Qwen2.5-1.5B and SmolLM2-1.7B) both flagged the **policy rule** as a decisive missing link and could not cite a complete documented chain from credential presentation to payment denial. Their outputs were constrained by model size and available excerpts (primarily OpenID4VP error codes and EUDI regulation pages). I do not treat their outputs as evidence.

**Selected open question (not previously closed by prior Grok PRs):** What is the actual documented status of the technical link between EUDI Wallet credential presentation (via OpenID4VP) and payment authorisation/denial under PSD2 SCA, and which links remain missing or voluntary as of December 2026?

## Primary sources examined

1. **OpenID for Verifiable Presentations 1.0** (Final, published 9 July 2025). 
   URL: https://openid.net/specs/openid-4-verifiable-presentations-1_0.html  
   Exact relevant content (Section 5.1 and 8.4): Defines optional `transaction_data` request parameter (base64url-encoded JSON array). “The transaction data mechanism enables a binding between the user's identification/authentication and the user’s authorization, for example to complete a payment transaction… This is achieved by signing the transaction data used for user authorization with the user-controlled key…” Wallets that do not support `transaction_data` MUST reject the request. Specific type values are out of scope for the base spec.

2. **EC Technical Specification 12 (TS12) – Specification of electronic payments Strong Customer Authentication (SCA) implementation with the wallet** (v1.0 published 5 December 2025; editorial v1.0.1 January 2026). 
   URL: https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts12-electronic-payments-SCA-implementation-with-wallet.md  
   Exact relevant content (Abstract + §1.1, §1.2, §2): “The present document specifies data structures and processing rules for conducting Strong Customer Authentication (SCA) according to [PSD2] with use of the European Digital Identity Wallets.” Focuses on SD-JWT VC + OpenID4VP. SCA Attestations are issued by the ASPSP into the Wallet Unit; later presented together with transactional data for Dynamic Linking. Distinguishes Issuer-requested vs Third-party-requested flows. Not a general commerce denial mechanism.

3. **Regulation (EU) 2024/1183** amending eIDAS (OJ L 2024/1183, 30 April 2024). 
   URL: https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32024R1183  
   Exact relevant content (recitals 3, 34, 56–57; Article 5a(15); Article 5f(2)): Use of the European Digital Identity Wallet is voluntary. “Persons who do not use European Digital Identity Wallets shall not be restricted or disadvantaged in access to public and private services…” Private relying parties required by law or contract to use strong user authentication (explicitly including banking and financial services) must accept the wallet upon the voluntary request of the user no later than 36 months after the relevant implementing acts (calculated as 24 December 2027). Micro and small enterprises exempt. Alternatives remain available.

Supporting reference (not primary for the core claim): Commission Delegated Regulation (EU) 2018/389 (PSD2 RTS on SCA) continues to govern when SCA is required for payment initiation.

## Separation of observation, interpretation, hypothesis

### FACT (directly observed in the cited primary sources)
- OpenID4VP 1.0 Final (9 July 2025) provides an optional technical hook (`transaction_data`) that can bind a credential presentation to authorisation of a specific transaction, with payment given as an explicit example.
- EC TS12 (Dec 2025 / Jan 2026) profiles this for PSD2 SCA using SCA Attestations issued by the payer’s ASPSP and OpenID4VP presentation of those attestations plus transaction data for dynamic linking.
- Regulation (EU) 2024/1183 makes wallet use voluntary for the user and requires acceptance by certain relying parties only upon the user’s request; it does not mandate replacement of existing authentication methods or create a universal economic access rule.

### TEXT/INTERPRETATION
- The combination of OpenID4VP `transaction_data` + TS12 SCA Attestation constitutes a documented technical pathway that can be used for payment authorisation (SCA + dynamic linking) when a user chooses to use the wallet and a PSP issues and requests the relevant attestation.
- This pathway is scoped to authentication/authorisation events under existing payment law (PSD2), not to a general “no buy/sell without mark” rule.
- The “policy rule” that decides whether to accept or decline a payment remains with the Payment Service Provider under PSD2 / RTS, not with the wallet protocol itself.

### HYPOTHESIS (unverified)
- A complete production end-to-end chain from credential issuance → verifier presentation → policy decision → payment denial exists in at least one EU Member State as of late 2026 and is mandatory for ordinary retail purchases.  
  **Status: UNVERIFIED / not supported by the sources examined.**

## Strong disconfirming explanation / refutation

The strongest available refutation of equating the current EUDI/OpenID4VP/TS12 stack with a Revelation 13-style universal economic restriction is structural and legal, not merely “not yet implemented”:

1. **Voluntariness is explicit in primary law** (Regulation (EU) 2024/1183 Art. 5a(15) and recitals): non-users must not be disadvantaged; other means of identification and authentication remain available.
2. **Acceptance obligation is request-triggered and sector-limited** (Art. 5f(2)): only certain private relying parties that already must perform strong user authentication, and only when the user asks to use the wallet. It does not create a new mandatory gate for all commerce.
3. **Technical scope is authentication, not denial of trade**: TS12 and OpenID4VP `transaction_data` enable binding of user consent to a specific payment for SCA purposes. Payment denial (or approval) continues to be decided by the PSP according to existing risk, sanctions, fraud, or balance rules — not by the absence of a wallet credential as a universal precondition.
4. **Missing links that remain**: No primary source examined documents a single EU production system in which ordinary retail POS or e-commerce payment is denied solely because the payer lacks or refuses an EUDI Wallet credential. Cash, existing cards, existing banking apps, and non-wallet SCA methods continue to function. Micro/small enterprises are exempt from the acceptance duty. Cross-border and offline scenarios retain additional gaps.

Functional similarity on criteria 1–5 (identification, presentation, policy-capable verifier, transaction binding) does **not** satisfy criteria 6–8 (coercion, lack of alternatives, explicit loyalty/worship linkage, and a single documented end-to-end universal system).

## Agreement / disagreement with local models

- **Agree** with both local models that a complete, documented, mandatory end-to-end chain from credential presentation to payment denial is not established in the available material, and that the policy decision layer is a real gap relative to any stronger claim.
- **Disagree / refine** the implication that the gap is merely “policy rule not yet written.” The primary legal texts already contain explicit voluntariness and alternative-preservation language that functions as a structural counter to universal mandatory denial.
- New observation relative to the 2026-12-27 cycle: the concrete profiling document (TS12) and the final OpenID4VP `transaction_data` mechanism were not cited by the local models; they exist and are more specific than the error-code excerpts the models received, yet still do not close the mandatory-denial hypothesis.

## Next question recommended for subsequent cycle

Narrow check: Obtain and quote the exact text of the SCA Attestation Rulebook(s) (or the current ARF Topic AA / SUA requirements) that govern issuance and relying-party presentation of SCA Attestations. Test whether any of them, or any national implementing measure published by 28 December 2026, requires a merchant or PSP to refuse a payment when the payer declines to present an EUDI Wallet credential, or whether they explicitly preserve non-wallet alternatives for the same transaction type.

## Sources list (primary)

- OpenID Foundation, OpenID for Verifiable Presentations 1.0, Final, 9 July 2025: https://openid.net/specs/openid-4-verifiable-presentations-1_0.html
- European Commission / EU Digital Identity Wallet programme, Technical Specification 12 (v1.0 / 1.0.1), December 2025–January 2026: https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts12-electronic-payments-SCA-implementation-with-wallet.md
- Regulation (EU) 2024/1183 of the European Parliament and of the Council of 11 April 2024, OJ L 2024/1183, 30 April 2024: https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32024R1183

All model output in this report is UNVERIFIED AI OUTPUT.