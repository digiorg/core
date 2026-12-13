# 389 — build-mode service image contract

Status: approved local contract; implementation and complete delivery remain subject to the gates below. #388 and the separate #390 contract remain unchanged.

## Behavior

Each service with explicit `build.enabled: true` may omit `image`. Any supplied string, including an empty or whitespace-only string, is ignored by the build deployment. Missing, null, or false build/enabled selects external mode after API pruning/defaulting: external image must be a nonempty string without ASCII whitespace and is used verbatim. This is not OCI validation, normalization, registry verification or a pull guarantee. Mixed services are evaluated independently. A build awaiting Gitea/CI remains pending, never silently falls back to an external image. No placeholder, automatic build enablement or migration is introduced.

The structural service-item schema requires `name` and `port` and uses `anyOf`: either explicit true build, or an image with minLength 1 and pattern excluding ASCII 09–0D and 20. The escaped expression is accepted by both Kubernetes RE2 and the Portal JavaScript validator; actual generated Crossplane CRDs still require separate testing. The existing other field types, defaults and identity are preserved.

## Compatibility and rollback

Historical external images that violate the rule can cause a service-spec update to be rejected until the user supplies a conforming image. Chris accepted this narrow restriction; it is not permission to migrate existing claims, grandfather them, or waive other valid-external or build compatibility. Metadata and controller update semantics must be measured independently; absence of an inventory means affected live objects are unknown.

Once image-less build claims exist, the supported rollback retains the compatible conditional XRD and rolls code/Composition back only to versions demonstrated compatible. Reinstating the old unconditional image-required schema is an unsupported negative control: a stored image-less build claim remains readable but port update fails. Contracting that schema requires a separately approved reconciliation. API-only synthetic tests cannot prove actual Crossplane propagation or a deployed rollback.

## Evidence gates

1. Kubernetes 1.36.1 structural admission: old/new create, read, update and schema-preserving rollback; distinguish null pruning from omission and cover mixed services. Actual Crossplane-generated Claim/XR CRDs and propagation remain a separate mandatory future gate.
2. Portal: actual ingestor provider, RJSF, claim action, serialization and generated task; invalid external input must not reach mocked publisher transport. Node 22 and pinned Yarn/dependencies; only approved native same-version patch metadata maintenance.
3. Unchanged Composition: actual KCL renders with synthetic observations for digest and observed pull-secret readiness, pending, current, stale and mixed external cases. A rendered Service is not readiness, and tests are not controller/runtime evidence.
4. Exact candidate matrix, immutable independent review, authoritative CI, human publication/merge and separately authorized runtime acceptance remain distinct. No issue-completion or deployed acceptance follows from local checks alone.
