# 389 — implementation and validation plan

The approved local change is a structural conditional XRD and a guard in the existing Portal claim-action patch. Portal must consume the actual XRD schema, preserve form defaults and refuse invalid external images before a manifest is published. Catalog Composition production source remains unchanged; its digest and observed pull-secret gates are exercised with real KCL and synthetic observations.

1. Reproduce old admission and Portal failures, then test the candidate through Kubernetes 1.36.1 and the installed Node 22/Yarn 4.4.1 Portal packages. Preserve replay source, request/readback bytes, tests, results and identities.
2. Exercise old stored claims under the candidate, including the accepted external-image correction path, valid external/build/mixed updates and supported rollback with the candidate schema retained. Old unconditional-schema restoration is an unsupported negative control, not a supported rollback.
3. Run focused provider/form/action/task/publisher and real Composition render regressions. Use no placeholders, migration, shared runtime, production Composition change or full OCI-policy expansion.
4. Freeze an exact source/evidence packet only after the required local matrix and scope checks are complete. Simon binds the existing independent-review task to it. Actual Crossplane 2.3.3 generated CRDs/propagation remain separately required and currently unauthorized; local API admission is not a substitute.
5. Authoritative exact-revision CI, human-approved publication/merge and separately authorized runtime acceptance remain future gates. They must not be inferred from local tests.
