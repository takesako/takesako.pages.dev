# AI development instructions

- Build a static, responsive bilingual portfolio for takesako. Use semantic HTML, accessible navigation and lightweight CSS/JS.
- `portfolio.yaml` is canonical; regenerate JSON with `convert.py`. `portfolio.md` is a reading snapshot of the original export and must not override the YAML.
- Preserve researchmap IDs, original field names, multilingual values, dates and links. Never invent translations or missing dates. Interpret the exact end-date `9999` as ongoing only in the UI.
- Render sections as appropriate; sort dated items newest first while retaining original data. Preserve partial date precision.
- Provide Home, Games, Projects, Research, Talks, Education, Biography and Support. Avoid duplicating records across sections; cross-link as needed.
- Games are proposed additions marked `needs_review`; verify before publication. Do not invent screenshots, links or releases.
- Treat `support.md` as draft copy. Support is voluntary and separate from institutional affiliations. Do not activate payment buttons until payment links and recipient are explicitly approved. Do not imply tax deductibility, official endorsement or a donation-based entitlement.
- Respect disclosure flags, do not publish hidden identifiers or private contact details. Escape all imported content and validate external URLs. Review all public content before deploying. Never publish the original ZIP or credentials.
- Do not deploy without explicit instruction. No framework assumed; static HTML is sufficient.
