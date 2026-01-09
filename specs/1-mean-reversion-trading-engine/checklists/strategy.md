# Strategy Logic Checklist: Nasdaq Mean-Reversion Engine

**Purpose**: Validate the quality, clarity, and completeness of the trading strategy requirements.
**Focus**: Technical Indicators & Decision Rules
**Audience**: Developers (Implementation) & QA (Test Design)
**Feature**: specs/1-mean-reversion-trading-engine/spec.md

## Technical Indicator Requirements

- [ ] CHK001 - Is the calculation method for the 20-day Z-score explicitly defined (e.g., population vs. sample standard deviation)? [Clarity, Spec §FR-005]
- [ ] CHK002 - Are the specific RSI period (14) and calculation type (Wilder's vs. Standard SMA) clearly specified? [Clarity, Spec §FR-006]
- [ ] CHK003 - Is the 200-day Trend filter logic consistent between BUY and SELL scenarios? [Consistency, Spec §FR-007]
- [ ] CHK004 - Is the "252-day mean" for volatility calculated as a rolling window or a fixed historical average? [Ambiguity, Spec §FR-008]
- [ ] CHK005 - Are requirements defined for how to handle "cold start" periods where 200 or 252 days of data are not yet available? [Completeness, Gap]
- [ ] CHK006 - Does the spec define the lookback behavior for the 20-day rolling volatility? [Clarity, Spec §FR-008]

## Decision Rule Quality

- [ ] CHK007 - Are the specific thresholds for "oversold" (e.g., RSI < 30 AND Z-score < -1.5) defined as inclusive or exclusive? [Clarity, Spec §FR-009]
- [ ] CHK008 - Is the "HOLD" action explicitly defined for cases where indicators conflict (e.g., RSI oversold but Z-score neutral)? [Consistency, Spec §FR-011]
- [ ] CHK009 - Does the spec define the priority between RSI and Z-score signals if they disagree? [Conflict, Spec §FR-009/010]
- [ ] CHK010 - Are the definitions for "uptrend" and "downtrend" mutually exclusive and collectively exhaustive? [Logic, Spec §FR-007]
- [ ] CHK011 - Is the "low volatility" state defined with a specific numeric threshold or just a relative comparison? [Clarity, Spec §FR-008]

## Scenario & Edge Case Coverage

- [ ] CHK012 - Are requirements defined for behavior during market holidays or non-trading days in the lookback period? [Coverage, Gap]
- [ ] CHK013 - Is the behavior specified for "zero volatility" scenarios (e.g., flat price action) where Z-score denominators might be zero? [Edge Case, Gap]
- [ ] CHK014 - Does the spec define how the engine should handle "gap up/down" opens relative to the previous day's adjusted close? [Coverage, Gap]

## Notes

- Items marked [Gap] represent areas where the strategy logic may need further detail in the specification before implementation.
- This checklist ensures the *math* and *rules* are clear enough for a developer to implement and a tester to verify without ambiguity.
