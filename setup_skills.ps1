# Run this script in Windows PowerShell inside the vaultzero-antigravity-kit folder
Write-Host "Installing verified skills.sh packages for Google Antigravity (Model: Hydrogen)..." -ForegroundColor Cyan

npx skills add https://github.com/coreyhaines31/marketingskills --skill seo-audit programmatic-seo content-strategy cro copywriting analytics-tracking
npx skills add https://github.com/anthropics/skills --skill frontend-design
npx skills add https://github.com/vercel-labs/agent-skills --skill vercel-react-best-practices deploy-to-vercel
npx skills add https://github.com/openai/skills --skill playwright
npx skills add https://github.com/obra/superpowers --skill systematic-debugging
npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit

Write-Host "All skills installed! Now open this folder in Google Antigravity." -ForegroundColor Green
