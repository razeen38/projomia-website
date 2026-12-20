# Projomia website

Source for the public website at https://projomia.com/.

- App Store: https://apps.apple.com/app/projomia/id6833906753
- Privacy: https://projomia.com/privacy/
- Support: https://projomia.com/support/ — support@projomia.com
- Security contact: https://projomia.com/.well-known/security.txt

## Product evaluation

The [public product facts](https://projomia.com/product-facts.json) are the source
for the English and Arabic evaluation pages, homepage app metadata and
`llms.txt`. When a release or pricing change ships, update the facts and its
evidence, then regenerate the static files from the repository root.

```sh
python3 .github/scripts/render_product_facts.py
python3 .github/scripts/render_product_facts.py --check
```

Update sitemap modification dates for affected pages when their public content
changes. GitHub Pages serves the committed files from `main`.
