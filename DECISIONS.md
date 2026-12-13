# Design and trust boundaries

## Agreement and failure

Each standalone GenVM v0.4 contract fetches from a fixed HTTPS host inside a nondeterministic function. It selects relevant fields and serializes the observation as sorted JSON. Validators use strict equality on that observation. No model interprets text. Each observation uses one upstream service. Consensus does not make that service infallible.

Malformed input rejects the call. An unavailable source or a caught processing error returns INSUFFICIENT_EVIDENCE. Never interpret that result as a failed claim. A change between validator observations can prevent agreement. Check finality, consensus acceptance, execution return and the stored verdict separately.

## Signals and limits

- BurnProof and TreasuryProof check the transaction ID and success status and bind logs to the transaction and block number. Duplicate token log indices and incomplete pages invalidate evidence. Arithmetic uses integers in raw units. ERC-20 events can be misleading. Neither contract verifies internal accounting, the issuer, supply changes or treasury ownership.
- ListingProof is a current observation. Order restrictions matter independently of whether a product exists.
- AuditProof compares Git metadata to a supplied reference. Establish the trusted blob ID separately. A matching name alone is insufficient.
- PartnershipProof addresses a unilateral announcement problem. Each attestation binds a repository, document hash and sorted address pair. A wallet cannot act for its peer. The most recent matching case per signer is indexed and old cases remain readable. Attestations are historical with no revocation or expiry. One operator can control two wallets. External identity checks are required.

## Testing history

Two initial StudioNet writes returned INSUFFICIENT_EVIDENCE because the assumed block hash was absent from the parent transaction payload. The receipts in evidence/initial are historical diagnostics only. The revised policies use block number and transaction hash and prefer the complete embedded transfer list. Only top-level evidence files correspond to the active contracts.

The same Ethereum transaction exercises two separate assets and different account pairs. The relationship example uses disposable keys and an existing public document as a neutral fixture. There is no endorsement by the repository owner.
