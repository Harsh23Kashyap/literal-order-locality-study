# website

Static Vite and TypeScript site for this study. build/project_data.py projects the result files into public/data.json; build/check_projection.py checks that projection, and every number shown comes from claims.json.

```
npm ci
npm run build      # writes dist/
npm run check
npm run preview    # 127.0.0.1 only
```

SITE_BASE sets the base path (default "./"). The page carries a noindex meta tag. Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
