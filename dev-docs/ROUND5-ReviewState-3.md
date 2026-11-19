**Scoped addendum — State GO for R5-001 and R5-002.** Shared diff SHA-256 `9831a0a1826e19427aa1c97a3561e5e3ec10a9ead791800e434032e3deaab3a6` matched at entry and exit.

The fixture counts sibling journal opens after injecting the missing-name fault and stops at the checked writable retry, or when replacement is refused during the scan. The original missing-dependency and healthy-child replacement cases still verify refusal, retained reads, and lease release. [Fixture](../gyldan-shared/include/gyldan/shared/native_fault_test.cpp#L103), [assertions](../gyldan-shared/tests/native_fault_test.cpp#L488)

The lane owner reported `shared.native_fault` passed on DABEEST Debug in 34.47 seconds. This addendum was a source-only check.
