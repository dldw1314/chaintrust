# ChainTrust

Five independently deployable GenLayer contracts for checking narrow Web3 disclosures. Each case pairs a precise claim with a public source and a machine-readable observation. The contracts are read-only with respect to external systems and never move assets.

## Review a case without a wallet transaction

1. Choose an Evidence link below. Copy the value at `write.key`.
2. Open the corresponding contract in Studio and call the view `get_case` with that exact key.
3. Compare the result with `write.result` and follow the source. For PartnershipProof, use `peer_case` to look up the other wallet's earlier attestation.

## StudioNet

- [AuditProof](contracts/AuditProof.py) | [Explorer](https://explorer-studio.genlayer.com/address/0xC72218522CB51796DcB8Eec38a8C3eB2BDE4e6Bf) | [Studio](https://studio.genlayer.com/?import-contract=0xC72218522CB51796DcB8Eec38a8C3eB2BDE4e6Bf) | [Evidence](evidence/AuditProof.json)
- [BurnProof](contracts/BurnProof.py) | [Explorer](https://explorer-studio.genlayer.com/address/0xb239359B0697Be24a367Fd3F66c6D8EF4EDA86BB) | [Studio](https://studio.genlayer.com/?import-contract=0xb239359B0697Be24a367Fd3F66c6D8EF4EDA86BB) | [Evidence](evidence/BurnProof.json)
- [ListingProof](contracts/ListingProof.py) | [Explorer](https://explorer-studio.genlayer.com/address/0x69229942b2b55c855ccFceeD3B61F3f125aF9616) | [Studio](https://studio.genlayer.com/?import-contract=0x69229942b2b55c855ccFceeD3B61F3f125aF9616) | [Evidence](evidence/ListingProof.json)
- [PartnershipProof](contracts/PartnershipProof.py) | [Explorer](https://explorer-studio.genlayer.com/address/0xb3c9C1Be65EbFAd3fC40F328394B2669cEfDdB84) | [Studio](https://studio.genlayer.com/?import-contract=0xb3c9C1Be65EbFAd3fC40F328394B2669cEfDdB84) | [Evidence](evidence/PartnershipProof.json)
- [TreasuryProof](contracts/TreasuryProof.py) | [Explorer](https://explorer-studio.genlayer.com/address/0x0586A24C7a42C1d35C4CFBDdbF258BE145Ab3a14) | [Studio](https://studio.genlayer.com/?import-contract=0x0586A24C7a42C1d35C4CFBDdbF258BE145Ab3a14) | [Evidence](evidence/TreasuryProof.json)

## Reproduce

Run `python check_evidence.py` to check local receipt consistency and deployed source hashes. This offline check does not independently authenticate chain state.

- See [input formats](CONTRACTS.md) and [design limits](DECISIONS.md).
- Run `python -m unittest discover -s tests -v` in Python 3.12. These tests use a small in-memory SDK substitute and synthetic responses.
- Install `genlayer-py==0.19.0` and run `python studio.py` from the repository root to recheck the saved transactions and views. Keep the original evidence directory intact for readback. Missing cases or changed contract files initiate fresh StudioNet transactions with test fees.
- For an independent run use a separate copy with an empty evidence directory. The script generates ephemeral wallets and checks finality, consensus outcome, execution return and expected verdict. If interrupted between the two attestations, restart that demonstration with a fresh pair in a clean working copy. Live data may change.

The example wallets are test identities. Neither the onchain transfer sample nor the GitHub document implies a relationship with the project, repository owners or any real organization.
