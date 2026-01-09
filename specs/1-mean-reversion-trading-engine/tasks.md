---

description: "Task list template for feature implementation"
---

# Tasks: Nasdaq Mean-Reversion Trading Engine

**Input**: Design documents from `specs/1-mean-reversion-trading-engine/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

---

## Phase 1: Setup

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per implementation plan.
- [X] T002 Configure linting and formatting tools.
- [X] T003 Initialize Python project with core dependencies (pandas, numpy, ta).

---

## Phase 2: Foundational Data and Indicator Framework

**Purpose**: Implement core data handling and indicator calculation capabilities.

- [X] T004 Implement data fetching abstraction (`src/data_fetcher.py`).
- [X] T005 Implement Z-score calculation (20-day) (`src/indicators.py`).
- [X] T006 Implement RSI calculation (14-day) (`src/indicators.py`).
- [X] T007 Implement 200-day SMA calculation (`src/indicators.py`).
- [X] T008 Implement volatility calculation (20-day rolling) (`src/indicators.py`).

---

## Phase 3: User Story 3 - Configure and Utilize Inputs (Priority: P1) 🎯 MVP

**Goal**: Allow users to configure trading symbol, capital, and risk per trade.

**Independent Test**: The engine can be initiated with different valid inputs, and the system correctly uses these inputs for data fetching and decision making.

- [X] T009 Implement input argument parsing for symbol, portfolio capital, and risk per trade (`src/cli.py`).
- [X] T010 Implement input validation for non-numeric or negative values (`src/cli.py` or `src/trading_engine.py`).
- [X] T011 Pass parsed and validated inputs to the trading engine (`src/cli.py`).
- [X] [US3] Write unit tests for input parsing and validation (`tests/test_cli.py`).

---

## Phase 4: User Story 4 - Strategy Application and Filters (Priority: P2)

**Goal**: Implement the trend and volatility filters, and define specific indicator thresholds.

**Independent Test**: The engine successfully calculates indicators and applies filters, and these intermediate calculations can be inspected.

- [X] T012 Implement 200-day trend filter logic (price vs. SMA) (`src/strategy.py`).
- [X] T013 Implement volatility regime filter logic (20-day vol vs. 252-day mean) (`src/strategy.py`).
- [X] T014 Define specific thresholds for oversold (RSI < 30, Z-score < -1.5) and overbought (RSI > 70, Z-score > 1.5) conditions (`src/strategy.py`).
- [X] [US4] Write unit tests for filter logic and thresholds (`tests/test_strategy.py`).

---

## Phase 5: User Story 1 - Generate Trading Action (Priority: P1) 🎯 MVP

**Goal**: Generate the core trading action (BUY/SELL/HOLD) based on strategy and inputs.

**Independent Test**: The engine can be run with sample data and parameters, and the output action can be verified against predefined expected outcomes based on the strategy rules.

- [X] T015 Implement core decision logic combining indicators, filters, and rules (`src/strategy.py`).
- [X] T016 Integrate decision logic into the trading engine orchestration (`src/trading_engine.py`).
- [X] T017 Output the determined trading action (`src/cli.py` / `src/trading_engine.py`).
- [X] [US1] Write unit tests for trading action generation logic (`tests/test_strategy.py`, `tests/test_trading_engine.py`).

---

## Phase 6: User Story 2 - Calculate Trade Execution Details (Priority: P1) 🎯 MVP

**Goal**: Calculate shares, entry price, stop loss, and risk amount for a trade.

**Independent Test**: Given the engine determines a BUY/SELL action and has access to capital, risk percentage, and market data, the calculated shares, prices, and risk amount can be verified against the defined calculation logic.

- [X] T018 Implement entry price determination (current market price) (`src/trading_engine.py`).
- [X] T019 Implement stop loss price determination (using fixed fractional risk and the definition in FR-015) (`src/trading_engine.py`).
- [X] T020 Implement risk amount calculation (`src/trading_engine.py`).
- [X] T021 Implement number of shares calculation (`src/trading_engine.py`).
- [X] T022 Output trade execution details (shares, entry price, stop loss, risk amount) (`src/cli.py` / `src/trading_engine.py`).
- [X] [US2] Write unit tests for trade execution calculations (`tests/test_trading_engine.py`).

---

## Phase 7: User Story 5 - Adhere to Trading Constraints (Priority: P2)

**Goal**: Ensure the engine adheres to all specified trading constraints.

**Independent Test**: The engine's output and behavior are validated to ensure no leverage is used, cash balance never becomes negative, and the same inputs always produce the same outputs.

- [X] T025 Implement and test checks for no leverage (`src/trading_engine.py`).
- [X] T026 Implement and test checks for no negative cash balance (`src/trading_engine.py`).
- [X] T027 Ensure deterministic logic in all calculations (`src/strategy.py`, `src/trading_engine.py`).

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories, final checks, and documentation.

- [X] T028 Add comprehensive logging for engine operations (`src/trading_engine.py`).
- [X] T029 Write README documentation for the project.
- [X] T030 Final code review and refactoring for clarity and adherence to style.
- [X] T031 Perform integration tests covering end-to-end flow (`tests/test_trading_engine.py`).

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS US1, US2, US4.
- **User Story 3 (Phase 3)**: Depends on Setup. P1 - can start early, supports other stories.
- **User Story 4 (Phase 4)**: Depends on Foundational. P2 - implements filters needed for US1.
- **User Story 1 (Phase 5)**: Depends on Foundational, US3, US4. P1 - core action generation.
- **User Story 2 (Phase 6)**: Depends on US1, US3, Foundational (for calculations). P1 - trade execution details.
- **User Story 5 (Phase 7)**: Depends on all implementation tasks for verification. P2.
- **Polish (Final Phase)**: Depends on all user stories being complete.

### User Story Dependencies

- **US3 (Inputs)**: Independent of other stories.
- **US4 (Filters)**: Depends on Foundational infrastructure.
- **US1 (Action)**: Depends on US3 (Inputs), Foundational (Indicators), US4 (Filters).
- **US2 (Execution Details)**: Depends on US1 (Action), US3 (Inputs), Foundational (Indicators/calculations), and REQUIRES CLARIFICATION on stop loss distance.
- **US5 (Constraints)**: Verification task that spans all implementation.

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models/Entities mapped to tasks before services/logic
- Services/logic before endpoints/CLI output

### Parallel Opportunities

- All Setup tasks (Phase 1) can run in parallel.
- Foundational indicator calculations (T005-T008) can run in parallel.
- User Story 3 tasks can run in parallel.
- US3 and Foundational tasks can overlap.
- US1 and US2 can be worked on concurrently if US4 logic is sufficiently defined and stop loss clarification is resolved.

---

## Implementation Strategy

### MVP First (User Story 1, 3, and foundational work)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational Data and Indicator Framework.
3. Complete Phase 3: User Story 3 (Inputs).
4. Complete Phase 4: User Story 4 (Strategy Application and Filters).
5. Complete Phase 5: User Story 1 (Generate Trading Action).
6. **STOP and VALIDATE**: Ensure core action generation works with inputs and strategy.
7. **Address Stop Loss Clarification**: Obtain and implement stop loss calculation logic.
8. Complete Phase 6: User Story 2 (Calculate Trade Execution Details).
9. Complete Phase 7: User Story 5 (Constraint Adherence).
10. Complete Final Phase: Polish.

### Incremental Delivery

Deliver value incrementally: First, the engine should be able to generate BUY/SELL/HOLD actions (US1, US3, US4, Foundational). Then, add detailed trade execution details (US2). Finally, ensure all constraints are met and polish (US5, Polish).

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup and Foundational phases together.
2. Once Foundational is done:
   - Developer A: User Story 3 (Inputs).
   - Developer B: User Story 4 (Filters).
   - Developer C: User Story 1 (Trading Action - depends on A & B).
3. Once US1 is done:
   - Developer C (or another): User Story 2 (Execution Details - depends on US1, US3, and stop loss clarification).
4. All developers can contribute to US5 verification and Polish phase.

---

## Notes

- Tasks are organized by user story priority and dependencies.
- Tests are included as part of each user story phase.
- The plan assumes the stop loss calculation clarification will be resolved to fully implement US2.
