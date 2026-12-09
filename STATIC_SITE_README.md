# TravelGo deployment

This repository's Pages site is a static travel-planning landing page. It does
not run the Django backend, so live schedules, search, accounts, and bookings
are unavailable.

The GitHub Actions workflow builds and publishes the site on pushes to `main`.
The public site URL is:

https://mr-affan082.github.io/GAVKR-TravelGo/

## Deploy the Django app to Render

The GitHub Pages site above is only a static preview. To deploy the full Django
app, connect this GitHub repository to Render as a Blueprint and apply the
root-level `render.yaml`. The Blueprint creates a Python web service and
PostgreSQL database, runs migrations, collects static files, and seeds sample
travel data on the first deploy.

This Blueprint uses Render's free plans for a demo. Free web services can sleep
when idle, and free PostgreSQL databases expire after 30 days. Do not use this
configuration for persistent production bookings. See
https://render.com/docs/free for current limitations.

After deployment, the Django app will be available at the `.onrender.com` URL
shown in the Render dashboard. To run locally, use `npm run dev`; this starts
the Django app through the local gateway.
