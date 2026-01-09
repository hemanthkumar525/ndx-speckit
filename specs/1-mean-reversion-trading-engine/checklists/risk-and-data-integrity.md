# Risk & Data Integrity Checklist: Nasdaq Mean-Reversion Engine

**Purpose**: Validate the quality and completeness of risk management and data handling requirements.
**Focus**: Risk/Safety Constraints & Data Integrity
**Audience**: Developers (Implementation) & Reviewers (Gate)
**Feature**: specs/1-mean-reversion-trading-engine/spec.md

## Risk Management Requirements

- [ ] CHK001 - Are the "no leverage" constraints defined with specific mathematical bounds? [Clarity, Spec §FR-017]
- [ ] CHK002 - Is "negative cash" prevention behavior defined for edge cases (e.g., slippage simulation)? [Edge Case, Spec §FR-018]
- [ ] CHK003 - Is the specific formula for "Stop_Distance" unambiguously defined? [Clarity, Spec §FR-015]
- [ ] CHK004 - Are rounding rules for "Shares" calculation explicitly specified (e.g., floor vs. round)? [Clarity, Spec §FR-015]
- [ ] CHK005 - Is the behavior defined when calculated "Stop_Distance" is zero or negative? [Edge Case, Gap]
- [ ] CHK006 - Are risk calculation requirements consistent between BUY and SELL scenarios? [Consistency, Spec §FR-015]
- [ ] CHK007 - Is the maximum allowable "Risk_Per_Trade_Percentage" bounded to prevent catastrophic input errors? [Safety, Gap]

## Data Integrity Requirements

- [ ] CHK008 - Are requirements defined for handling missing or incomplete daily market data? [Coverage, Edge Case]
- [ ] CHK009 - Is "auto-adjusted prices" clearly defined (e.g., splits, dividends)? [Ambiguity, Spec §FR-004]
- [ ] CHK010 - Are minimum historical data requirements specified for indicator calculation (e.g., < 200 days)? [Completeness, Gap]
- [ ] CHK011 - Is the system behavior defined when "current price" is unavailable or stale? [Exception Flow, Gap]
- [ ] CHK012 - Are data validation rules specified for input symbols (e.g., invalid tickers)? [Input Validation, Gap]
- [ ] CHK013 - Is the specific source or format of "daily market data" strictly defined? [Clarity, Spec §FR-004]

## Determinism & Stability

- [ ] CHK014 - Are requirements defined to ensure identical outputs for identical inputs across different runs? [Repeatability, Spec §FR-019]
- [ ] CHK015 - Are precision/floating-point handling requirements specified to avoid calculation drift? [Precision, Gap]
- [ ] CHK016 - Is the order of operations for multiple filter applications (Z-score, RSI, etc.) explicitly defined? [Logic, Spec §FR-009]

## Notes

- Items marked [Gap] indicate requirements that may need to be added to the spec.
- This checklist validates that the safety mechanisms are *well-defined*, not that they are currently *implemented*.
