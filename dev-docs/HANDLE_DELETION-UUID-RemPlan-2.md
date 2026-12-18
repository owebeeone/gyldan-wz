# Main UUID deletion review remediation round 2

Target `main` for a GyldanDB alpha. These changes cover the root design and test strategy. Production code and catalogs are reference-only.

| Finding | Disposition | Design verification |
| --- | --- | --- |
| [Safety P2 on legacy creation](HANDLE_DELETION-UUID-ReviewSafety-2.md) | Require a private staged Cowar archive. Shared checks its actual manifest and member identities against the validated inventory before final publication. The coordinator holds exclusion and publishes the final name. A legacy database already present is refused because its writers lack the capture protocol. | Introduce a completed legacy creation between Shared validation and Cowar traversal. Require refusal with no final archive. Interrupt a legacy creation and check that any extra entries or failed validation also refuse publication. |
| Safety process and lock-lifetime qualification | Run the existing Cowar capture in a separate process against the staging destination. | Verify that reading operational lock files in the helper cannot release the coordinator's POSIX locks. Kill the coordinator and verify that the helper cannot publish a qualified archive. |

The existing Cowar reader exposes the validated manifest and payload checks. The current capture interface can write outside the source tree and refuses to overwrite an existing name. The staged route uses those capabilities. [Cowar reader](../gyldan-cowar/include/gyldan/cowar/archive.h) · [Cowar command contract](../gyldan-cowar/README.md)
