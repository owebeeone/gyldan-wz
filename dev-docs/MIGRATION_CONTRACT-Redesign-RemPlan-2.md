# Migration redesign second review correction

Target `main` for alpha. At `c9891770c4eb2284e9520910bdb822a1530f062b`,
Consistency reported GO and Safety confirmed its original findings closed.
Safety P2-9 remained open because checking current values could miss future
incompatible parent writes into an empty overlay slot or a new map key.

| Finding | Correction | Closure case |
| --- | --- | --- |
| Safety P2-9 | §7.2 checks structural live fallback for affected names in addition to projecting occupied slots. Refuse newly incompatible fallback in preflight and recheck under reservation. Apply the same rule to a direct compatible edit or schema-changing merge. | An empty root field and empty map would acquire different bindings from an existing overlay. Refuse before staging. In a compatible control, verify that later parent scalar and fresh-key writes flow normally and the earlier fixed view stays unchanged. |

The correction preserves ordinary overlay and COW ownership and uses the
planned candidate assessment and admission machinery.
