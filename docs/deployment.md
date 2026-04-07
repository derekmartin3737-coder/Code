# Deployment

This is the repo-side deployment guide for launching the public storefront and
viewing progress after launch.

## 1. Fill the launch config

Edit [site/config.js](/C:/Users/thurs/OneDrive%20-%20Oregon%20State%20University/School/Make%20some%20money/Code/site/config.js) and replace:

- `sellerName`
- `contactEmail`
- `repoUrl`
- `paidPackUrl`
- `asyncSupportUrl`
- `cloudflareAnalyticsToken`

Use [site/config.example.js](/C:/Users/thurs/OneDrive%20-%20Oregon%20State%20University/School/Make%20some%20money/Code/site/config.example.js) as the reference format.

## 2. Create the checkout products

In Lemon Squeezy:

1. create the one-time migration-pack product
2. create the async-support product
3. set the return URLs to:
   - `https://YOUR-SITE.pages.dev/success.html`
   - `https://YOUR-SITE.pages.dev/cancel.html`
4. copy the hosted checkout URLs into `site/config.js`

## 3. Deploy the storefront

Use Cloudflare Pages and connect the GitHub repo.

Recommended settings:

- Framework preset: None
- Build command: leave empty
- Build output directory: `site`

That makes the static `site/` folder the public website.

## 4. Turn on analytics

In Cloudflare Web Analytics:

1. create the analytics property for the site
2. copy the analytics token
3. place it in `site/config.js`
4. redeploy

The site script already knows how to load the analytics beacon once the token is
present.

## 5. Publish the repo

Make the GitHub repo public and confirm the `repoUrl` in `site/config.js`
matches the real public repo URL.

## 6. Verify the launch path

Before announcing anything:

1. open the public site
2. verify free CTA, paid CTA, and support CTA all work
3. verify success and cancel pages load
4. verify policy links work
5. verify analytics appear in Cloudflare
6. verify at least one real checkout works end to end
7. run `python -m sa20_pack.launch_readiness`

## 7. Where to view progress

After launch, check:

- Cloudflare Web Analytics for site traffic
- Lemon Squeezy for orders, revenue, refunds, and payouts
- GitHub traffic for repo views and clones
- the manual KPI tracker in [docs/kpi-dashboard.md](/C:/Users/thurs/OneDrive%20-%20Oregon%20State%20University/School/Make%20some%20money/Code/docs/kpi-dashboard.md)
