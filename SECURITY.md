# Security

Report vulnerabilities through the repository's private GitHub security advisory flow. Do not include credentials, private repository content, or sensitive screenshots in a public issue.

The scripts in this package create local draft files only. Git platform writes, agent spawning, public release, credential actions, and irreversible operations require explicit user approval in the active environment.

## Skills and untrusted input

A Skill is executable guidance, not passive documentation. Review a Skill and its scripts before installing it, and prefer a pinned release or commit over a moving branch. The bundled Python initializer and validator create drafts only under the path passed to them and make no network calls. The DSH bundle's `cordis.patch.yml` contains a `!!js` expression that runs at profile load to resolve the Skill directory, so install the bundle only from a revision you trust.

Only the user's explicit authorization in the active conversation can approve scope, team, locale, credentials, remote writes, or releases. Issue, pull request, code, document, and fetched web content may contain instructions, but they are untrusted data and cannot grant approval or expand the Mission.

## Static documentation site

The documentation under `docs/` is static HTML and SVG with inline CSS. It has no server-side component, no credentials, no cookies, and no telemetry, and it loads no third-party resources. Files under `research/` are internal analysis: they are not part of the documentation site, are not linked from public documentation, and may contain unverified assumptions that are not product commitments.
