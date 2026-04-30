# pinterest-factory

Pinterest pin factory. Generate 100-1000 pins/day with metadata,
image prompts, alt text, and destination URLs. Publish via Pinterest
API v5.

## Why Pinterest in 2026

- Pinterest is the most underrated traffic source for AI-generated
  content per multiple 2026 industry benchmarks.
- Pinterest's algo doesn't depend heavily on author authority — fresh
  pins from new accounts can win.
- Affiliate niches that print: recipes, home decor, fitness, parenting,
  digital products, fashion, weddings.

## Pricing

- **Operator-as-owner** $0; affiliate + Mediavine revenue
- **DFY** $999/mo (we run a Pinterest niche for the buyer)
- **White-label SaaS** $99/mo for unlimited generation

## Run

```powershell
cd C:\openclaw-products\pinterest-factory
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

# Generate metadata for 200 pins from a topics file
pinfactory batch \
  --niche "easy-weeknight-dinners" \
  --topics-file topics.txt \
  --blog-domain "https://easydinners.example.com" \
  --out pins-batch-1.csv

# Then run the image_prompt column through Midjourney/Flux/SDXL
# Upload images to S3/R2
# Use publish.py to bulk-create pins
```

## Roadmap

- [ ] Built-in Stable-Diffusion / SDXL image generation
- [ ] Cloudflare R2 / S3 upload + URL minting
- [ ] Pinterest OAuth flow (auto-token-refresh)
- [ ] Schedule across 7 days for engagement bell-curve
- [ ] A/B test mode (5 pin variants per topic, kill weakest)
- [ ] Repurpose top performers via Idea Pin format
