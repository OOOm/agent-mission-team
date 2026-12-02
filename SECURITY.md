# Security

Report vulnerabilities through the repository's private GitHub security advisory flow. Do not include credentials, private repository content, or sensitive screenshots in a public issue.

The scripts in this package create local draft files only. Git platform writes, agent spawning, public release, credential actions, and irreversible operations require explicit user approval in the active environment.

## Static documentation site

The documentation under `docs/` is static HTML and SVG with inline CSS. It has no server-side component, no credentials, no cookies, and no telemetry, and it loads no third-party resources. Files under `research/` are internal analysis: they are not part of the documentation site, are not linked from public documentation, and may contain unverified assumptions that are not product commitments.
