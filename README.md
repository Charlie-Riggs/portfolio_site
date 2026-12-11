# Charlie Riggs | AI Portfolio

A Django portfolio with five project pages and a site-wide assistant. The assistant answers from public portfolio records and links to the source pages. It works without an API key.

## Run locally

Use Python 3.13. From this folder, create an environment for a fresh checkout or use the existing workspace environment.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_portfolio
python manage.py test
python manage.py runserver 127.0.0.1:8010
```

Open http://127.0.0.1:8010/. Local settings use SQLite when `DATABASE_URL` is unset. Use `.env.example` as a reference for local settings. If you prefer the existing workspace environment, run the management commands with `../DjangoTwo/.venv/bin/python` from this folder.

## Deploy to GitHub and Render

This setup uses a **Free Render web service** and an externally supplied PostgreSQL connection, such as a **Neon Free** project within its quotas. The checked-in Blueprint declares only the web service. Render's own Free PostgreSQL is an alternative for short evaluations. It expires after 30 days, so it is a poor fit for a portfolio that must stay online longer. Check your selected plans before confirming any service creation. [Render Free limits](https://render.com/docs/free) · [Neon Free plan](https://neon.com/blog/neon-free-plan-1-gb-per-project)

### 1. Create the GitHub repository

In GitHub, create a repository under your account, for example `ai-portfolio`. On the creation form, leave README, license, and Git ignore initialization unchecked. Choose the visibility you intend for your submission. A private repository can be connected to Render, but instructors need access to read its source.

### 2. Commit and push this folder only

Open the terminal in the parent assignment workspace, then change into `portfolio_site`. Ensure that `git rev-parse --show-toplevel` points to the portfolio folder after initialization. Never initialize or push the parent assignment workspace.

```sh
cd portfolio_site
git status --short --branch
git remote add origin https://github.com/YOUR-GITHUB-USERNAME/ai-portfolio.git
git push -u origin main
```

The local portfolio repository has already been initialized and committed. To inspect what the first push will publish, run `git ls-files`. They should include the Django source, configuration, seed data, and `static/portfolio/`. The original projects and uploads, private Markdown documents, local database, `.env`, and virtual environment do not belong in the repository. Use the portfolio repository's URL for the assignment. The project-specific repositories linked inside the site are separate.

### 3. Set up the Render web service

For a manual deployment, choose **New → Web Service** in Render and connect the GitHub repository. Authorize Render to read that repository if requested. Select the `main` branch, leave **Root Directory** blank, choose the **Python** runtime, and choose the **Free** instance type. Enter these fields before creating the service.

| Field | Value |
| --- | --- |
| Build command | `bash build.sh` |
| Start command | `bash start.sh` |
| Health check path | `/health/` |
| Python version | `.python-version` selects Python 3.13 |

You can instead use **New → Blueprint** and select the repository after setting up PostgreSQL. `render.yaml` supplies the commands, Free plan and health check settings, generates the Django secret, and prompts for `DATABASE_URL`. Follow one method. [Render Django deploy guide](https://render.com/docs/deploy-django) · [Blueprint reference](https://render.com/docs/blueprint-spec)

### 4. Create and configure PostgreSQL

1. In Neon, create a project on **Free** in a region close to the Render service.
2. In **Connect**, select the project's database and role, then copy the **direct** PostgreSQL connection string. Keep the provider-supplied options, including TLS settings. Use that string for `DATABASE_URL`.
3. Keep the same database and branch for redeploys. The seeded portfolio content and contact messages are stored there. No Django administrator account is required to deploy or use the public site. Treat the database URL as a password. [Neon connection guide](https://neon.com/docs/connect/connect-from-any-app)

If you choose Render Free PostgreSQL for a short-lived evaluation, create it in the same Render region, then use its **internal** URL in step 5. Keep track of the expiration date before relying on that database. [Render PostgreSQL connections](https://render.com/docs/postgresql-creating-connecting)

### 5. Configure the production environment

For a manual deployment, use Render's **Environment** settings. Blueprint values already provided by the YAML need no duplicate entries.

| Variable | Production value |
| --- | --- |
| `DJANGO_SECRET_KEY` | Generate a unique secret in Render or generate one locally with `python -c 'import secrets; print(secrets.token_urlsafe(64))'`. Keep the same secret between deploys. |
| `DJANGO_DEBUG` | `0` |
| `DATABASE_URL` | PostgreSQL URL from step 4. Never commit it. |
| `DJANGO_TRUST_HTTPS_PROXY` | `1` on Render, which terminates HTTPS at its proxy |
| `DJANGO_ALLOWED_HOSTS` | Optional for the default Render domain. Set any additional exact hostnames as a comma-separated list, without scheme or path. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Optional for the default Render domain. Set additional origins as full HTTPS URLs separated by spaces or commas. |
| `PORTFOLIO_OPENAI_API_KEY` | Optional. Leave unset for the existing repository-backed assistant. |

The app adds Render's `RENDER_EXTERNAL_HOSTNAME` to allowed hosts and adds its HTTPS origin to trusted CSRF origins. Set explicit host and origin values for any extra domain before assigning it to the service. Gunicorn uses Render's assigned `PORT`. [Render environment variables](https://render.com/docs/environment-variables)

### 6. Deploy the application

Review the selected plan, environment, and commands, then create the web service or apply the Blueprint. Wait for the first deployment to finish. Build logs should show successful dependency installation, Django checks, and static collection. Startup logs should show migrations and `Portfolio content seeded.` before Gunicorn starts. Copy the Render HTTPS URL displayed by the dashboard. [Render health checks](https://render.com/docs/health-checks)

### 7. Populate and preserve the portfolio content

`start.sh` runs migrations and `seed_portfolio` against the same `DATABASE_URL` that Gunicorn uses, before serving requests. This works on Render Free without a pre-deploy command or shell. For an existing dashboard-managed service, update its **Start Command** to `bash start.sh` before redeploying. Render requires PostgreSQL and fails with a configuration error if `DATABASE_URL` is missing, even if debug is enabled. The command adds missing seed records and leaves existing content and admin edits in place. The site includes five project records and the required sixth showcase component, the working portfolio chatbot. The chatbot uses approved portfolio records and is available throughout the site.

Approved screenshots, headshot, the public résumé PDF, and the portfolio playback copy of the MP4 are versioned under `static/portfolio/media/` (about 11 MB total). WhiteNoise serves them from the files rebuilt by `collectstatic`. No persistent disk or runtime media uploads are needed. To change a public asset, commit a public-ready file and redeploy, then update the project image in Admin or the seed source for fresh databases. Keep raw assets and original project source in the private workspace.

### 8. Verify the live site

1. Visit the Render HTTPS URL and `/health/`. Expect the Home page to show five projects and the health route to return `ok`.
2. Open the project pages, play and seek the trailer, open the confusion matrix, and download the résumé PDF.
3. Use the chatbot and open a source link it returns. If you test the contact form, look for the on-screen confirmation.
4. Confirm the portfolio repository and live Render URL are both accessible to your evaluator. Submit those two URLs.

Free services can go idle, so allow for a cold start when opening the link for an interview. [Render Free behavior](https://render.com/docs/free)
