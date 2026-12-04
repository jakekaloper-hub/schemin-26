# Postseason event-to-folio evidence binding — acceptance handoff

This is a read-only candidate adapter over the existing tournament runtime, ceremonial draw and 44-folio Memo V5.5 previsualization. It neither fetches nor independently authenticates ESPN. Production must provide a trusted upstream evidence verifier and a separate trusted ceremonial precommit verifier; self-labelled or self-hashed evidence is not sufficient. No production approval or render eligibility is returned.

## Evidence chain

1. Qualification: verified league 1417621, season 2026, exactly seven seeds, non-reseed format. Source snapshot separate from pairing.
2. Pairing: full round's official fixture IDs and participants, source-linked qualification digest, fixed permanent arena. No scores or winners in this record. Prior round must already be certified.
3. Approved pool policy: scoped to the frozen pairing and current lexicon hash, explicit venue-specific allowed challenge IDs. World/Tech and Atlas authority must authenticate it. Physical-fit screening is additive, not permission to operate a challenge.
4. Ceremonial precommit: call prepareRoundDrawReceipts before results, persist complete round's receipts through an independently verifiable precommit record. Recompute exact ticket on replay; reject a post-result timestamp, substituted pool or mismatched fixture. Caller timestamps/hashes alone are not independent proof.
5. Results: separate provider evidence, exact original pairing, certified points/winner, explicit official tie-break evidence when tied. Only existing tournament runtime decides progression.
6. Folios: project only the requested issue's round and earlier certified context; opening/counterpressure never receive winner or score; decisive folios receive only their own certified result; recap requires the whole round closed. Later rounds cannot change earlier issue bindings. Final reveal, cover and memorial gates remain independent.

## Current execution and holds

The synthetic tests exercise full six-fixture progression and negative cases. No real entrants, pairing, selected obstacle, score or winner created. No live source ingestion, authenticated provider receipt store, approved environment/character reference mount, signed World/Tech pool policy, independent human/creator-separated acceptance or publication. Historical sources and active Atlas remain untouched. The ordinary previsualization compiler remains pre-lock and read-only; this adapter returns a separate facts overlay rather than mutating its source manifest. Actual ESPN bracket path must come from verified source pairing records, not guesses from seed order. The existing tournament runtime checks survivor membership, not independently verified ESPN branch identities; that is a responsibility of the trusted verifier.
