## Phase 1: CSV Credential Persistence and Auth Stability ✅
- [x] Persist simulated registered users into the required educational CSV files.
- [x] Load simulated users from persisted CSV data so registration survives app refreshes and sessions.
- [x] Keep the authenticated session stable while navigating between protected menu options.
- [x] Preserve clear educational warnings about insecure simulated credential storage.

## Phase 2: Required Authenticated Menu and CSV Weather History ✅
- [x] Organize the authenticated experience around the required numbered menu options.
- [x] Persist every weather consultation into the required global history CSV file.
- [x] Add personal city history lookup for the logged-in user using the global CSV data.
- [x] Keep global usage statistics and export behavior aligned with the global CSV history.

## Phase 3: AI Advice, About Section, Logout, and Validation ✅
- [x] Stabilize the AI advice option so missing credentials never log the user out or block other features.
- [x] Use the latest weather consultation as the AI context when a real key is available.
- [x] Add a complete About section with usage instructions, internal behavior, group name, and developer names.
- [x] Validate authentication, CSV persistence, weather history, statistics, AI blocked state, menu navigation, and logout.