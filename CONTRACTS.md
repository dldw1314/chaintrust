# Interface

Call verify(nonce, subject, terms_json) with three strings. The nonce is 1-32 lowercase alphanumeric characters. Encode terms as a JSON array of strings. The case key is the lowercase sender address followed by a hyphen and nonce. The view get_case(key) returns the stored record or {}. See studio.py for exact working inputs.

## BurnProof

Subject is a lowercase Ethereum transaction hash. Terms are [token, sender, raw_units]. The verdict SINK_MATCH means the sum sent from that address to the zero and dead addresses matched exactly. MISMATCH indicates a different total. Separate fields show both amounts. Sink transfers do not demonstrate supply reduction.

## TreasuryProof

Subject is a lowercase Ethereum transaction hash. Terms are [token, sender, recipient, raw_units]. Net is sent minus direct returns in the same transaction for that pair and token. Verdicts are EXACT, SHORT and EXCESS. No attribution of address ownership is made.

Both use lowercase Ethereum addresses, unsigned decimal integer strings and successful Blockscout transaction records. Only ERC-20 events are in scope. Paginated transfers are rejected as incomplete.

## ListingProof

Use ETH-USD and [] for the sample. The Coinbase Exchange product ID and both currencies must match. ONLINE, RESTRICTED and OFFLINE describe the observed market state. The contract records which restrictions applied. This makes no statement about asset contract addresses, liquidity or future trading.

## AuditProof

Subject is owner/repository. Terms are [filename.pdf, git_blob_sha]. The default branch audits directory must list that nonempty file. BLOB_MATCH and BLOB_CHANGED compare the observed Git object ID with the caller's reference. A missing file yields insufficient evidence. No inference about auditor identity or report quality is made.

## PartnershipProof

Subject is owner/repository. Terms are [wallet_a, wallet_b, readme_blob_sha]. Use distinct lowercase addresses in ascending order. Both wallets must submit identical subject and terms. A changed README produces DOCUMENT_CHANGED without recording an endorsement. The first attestation returns AWAITING_PEER. The other wallet receives BOTH_ATTESTED with the first record key. The sample uses a public README purely as a test document.
